#!/usr/bin/perl
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The KITSUNE Project
# KITSUNE CPS helper: serves the editor page to this Mac's own browser and moves bytes between it and the radio cable.
# Listens on 127.0.0.1 only, on a free port, and answers nobody without the one-time key in the address it opens.
# Only modules that come with every Perl are used.
use strict;
use warnings;
use IO::Socket::INET;
use IO::Select;
use IO::Handle;
use POSIX ();
use Fcntl qw(O_RDWR O_NOCTTY O_NONBLOCK);
use File::Basename qw(dirname);
use File::Path qw(make_path remove_tree);
use IPC::Open2 qw(open2);
use Time::HiRes qw(time sleep);
use Digest::SHA ();

my $dir = dirname(__FILE__);
my $mac = $^O eq 'darwin';
my $store = $mac ? "$ENV{HOME}/Library/Application Support/KITSUNE CPS/Backups" : ($ENV{KITSUNE_STORE} || "/tmp/kitsune-backups");

# ---- updates ----
# They go beside the backups, one folder per version, laid out like this one. The app itself is never changed.
my $support = $mac ? "$ENV{HOME}/Library/Application Support/KITSUNE CPS/Updates" : ($ENV{KITSUNE_UPDATES} || "/tmp/kitsune-updates");
my $from = 'https://raw.githubusercontent.com/DarthShibas/KITSUNE-RT-4D/main/update';
$from = $ENV{KITSUNE_FROM} if !$mac && $ENV{KITSUNE_FROM};	# tests

sub slurp { my $f = shift; open my $h, '<:raw', $f or return undef; local $/; my $d = <$h>; close $h; return $d }
sub spew { my ($f, $d) = @_; open my $h, '>:raw', $f or return 0; print {$h} $d; return close $h }
sub version { my $p = slurp("$_[0]/index.html") // ''; return $p =~ /id="ver">Version (\d+(?:\.\d+)+)</ ? $1 : '0' }
sub newer { my @a = split /\./, $_[0]; my @b = split /\./, $_[1]; for (0 .. 3) { my $c = ($a[$_] || 0) <=> ($b[$_] || 0); return $c > 0 if $c } return 0 }
sub versions { opendir my $d, $support or return (); my @v = sort { newer($a, $b) ? -1 : 1 } grep { /^\d+(\.\d+)+$/ } readdir $d; closedir $d; return @v }	# newest first
my $mine = version($dir);

# The app starts the newest version there is. One that was started twice without its page ever showing is passed over.
unless ($ENV{KITSUNE_CHILD}) {
	for my $v (versions()) {
		my $n = "$support/$v";
		if (!newer($v, $mine)) { remove_tree($n); next }	# the app is as new, or newer
		my $t = slurp("$n/tries") // '0';
		next if $t !~ /^[01]$/ || version($n) ne $v || system($^X, '-c', "$n/server.pl") != 0;
		spew("$n/tries", $t + 1) or next;
		$ENV{KITSUNE_CHILD} = 1;
		exec { $^X } $^X, "$n/server.pl";
	}
}
delete $ENV{KITSUNE_CHILD};

sub fetch {	# with the curl every Mac has: https only, and its certificate is checked
	my ($what, $max, $secs) = @_;
	my @c = ($mac ? '/usr/bin/curl' : 'curl', qw(--fail --silent --location --max-redirs 3), '--proto', $from =~ /^https:/ ? '=https' : '=http', '--proto-redir', '=https',
		'--connect-timeout', 5, '--max-time', $secs, '--max-filesize', $max, "$from/$what");
	open my $h, '-|', @c or return undef;
	binmode $h; local $/; my $d = <$h>;
	return close($h) && defined $d && length $d <= $max ? $d : undef;
}
# The list of all DMR users from RadioID.net, the one file they publish for this. Kept for a day: they make it once a day
my $users = $mac ? "$ENV{HOME}/Library/Application Support/KITSUNE CPS/DMR users.csv" : ($ENV{KITSUNE_USERS} || '/tmp/kitsune-users.csv');
my $userurl = !$mac && $ENV{KITSUNE_USERURL} || 'https://radioid.net/static/user.csv';	# tests
sub userlist {
	my $fresh = -s $users && -M $users < 0.9 && -M _ > -1;
	if (!$fresh) {
		eval { make_path(dirname($users)); 1 };
		my $ok = system($mac ? '/usr/bin/curl' : 'curl', qw(--fail --silent --location --compressed --max-redirs 3), '--proto', $userurl =~ /^https:/ ? '=https' : '=http', '--proto-redir', '=https',
			'--connect-timeout', 10, '--max-time', 300, '--max-filesize', 60_000_000, '--output', "$users.new", $userurl) == 0 && -s "$users.new" && -s _ < 60_000_000;
		if ($ok && open my $h, '<:raw', "$users.new") { read $h, my $b, 200; close $h; $ok = $b =~ /^\W*RADIO_ID,/i }
		unless ($ok && rename "$users.new", $users) { unlink "$users.new"; return undef }
	}
	return slurp($users);
}

sub news { my $t = fetch('latest.txt', 20000, $_[0]) // return undef; return $t =~ /\AKITSUNE-CPS-UPDATE 1\nversion \d+(?:\.\d+)+\nbundle [\w.-]+ \d+ [0-9a-f]{64}\n/ ? $t : undef }

# Radio firmware comes on its own too, without a new version of the program: update/firmware/latest.txt has a line for each radio
# (id, file, size, checksum, the program version it needs, its name) and notes. What was fetched is kept beside the updates.
my $fwdir = "$support/firmware";
my $fwline = qr/fw (\w+) ([A-Za-z0-9][\w.-]*\.bin) (\d+) ([0-9a-f]{64}) (\d+(?:\.\d+)+) ([A-Z]+ v\d+(?:\.\d+)+)/;
sub fwnews { my $t = fetch('firmware/latest.txt', 60000, $_[0]) // return undef; return $t =~ /\AKITSUNE-FIRMWARE 1\n(?:$fwline\n|note \w+ [^\n]*\n)+\z/ ? $t : undef }
sub fwget {	# one radio's firmware. Gives back an error, or nothing
	my $id = shift;
	my $t = fwnews(20) // return "Couldn't reach GitHub, or it had no firmware list. Check the internet connection and try again.";
	my ($l) = grep { /^fw \Q$id\E / } split /\n/, $t;
	return 'There is no firmware for this radio on GitHub.' unless defined $l && $l =~ /^$fwline$/;
	my ($file, $size, $sum) = ($2, $3, $4);
	return 'The firmware file is not what was announced. Nothing was changed.' if $size < 1024 || $size > 2_000_000;
	my $d = fetch("firmware/$file", $size, 120) // return "The download didn't finish. Nothing was changed; try again in a few minutes.";
	return "The download doesn't match its checksum, so it was thrown away. Nothing was changed; try again in a few minutes."
		unless length $d == $size && Digest::SHA::sha256_hex($d) eq $sum;
	my $old = (slurp("$fwdir/$id.txt") // '') =~ /^$fwline$/m ? $2 : '';
	eval { make_path($fwdir); 1 } && spew("$fwdir/$file", $d) && spew("$fwdir/$id.txt", join '', map { "$_\n" } $l, grep { /^note \Q$id\E / } split /\n/, $t)
		or return "The firmware couldn't be saved: $!";
	unlink "$fwdir/$old" if length $old && $old ne $file;
	return '';
}
sub fwhave {	# what was fetched, if it is still whole
	opendir my $d, $fwdir or return '';
	my @t = map { slurp("$fwdir/$_") // '' } sort grep { /^\w+\.txt$/ } readdir $d;
	closedir $d;
	return join '', grep { /^$fwline$/m && Digest::SHA::sha256_hex(slurp("$fwdir/$2") // '') eq $4 } @t;
}

# The lists behind FCC rules, Band plan and Add channels: the one on GitHub, or the one that came with the program if that can't be had, isn't right or is older
my $lfrom = qr{https://(?:[\w-]+\.)*(?:gov|army\.mil|amsat\.org|ariss\.org|arrl\.org|ncvec\.org)/[^\s|<>"]*};
my $lnum = qr/\d+(?:\.\d+)?/;
my %lline = (
	rules => qr/item (?:rule|exam|idea) \w+ \d{4}-\d\d-\d\d (?:\d{4}-\d\d-\d\d|none) [TGEM]+|(?:title|text|do) [^\n]+|link [^\n|]+\|$lfrom/,
	bands => qr/band (?:shortwave|vhf) $lnum $lnum [^\n]+|(?:use|also) [^\n]+|seg [TGE]+ $lnum $lnum (?:cw|data|voice|all)|power [TGE]+ [^\n]+|spot (?:cw|data|voice|all|listen|dial) $lnum(?:-$lnum)? [^\n]+|chan [MN] [^\n|]+\|$lnum(?: $lnum)*\|[^\n|]+\|[^\n|]+|about [TGEMN]+ [^\n]+|link [^\n|]+\|$lfrom/,
	channels => qr/set (?:both|listen) [^\n]+|part [^\n]+|dates \d{4}-\d\d-\d\d \d{4}-\d\d-\d\d|text [^\n]+|link [^\n|]+\|$lfrom|ch \d+\.\d{4} \d+\.\d{4} (?:N?FM|AM|USB) (?:-|\d+\.\d) [\w .\/-]{2,12}(?:\|[^\n|]+(?:\|\d{1,3})?)?/);
sub list {
	my ($n, $new) = @_; my $have = slurp("$dir/$n.txt") // '';
	return "program\n$have" unless $new;
	my $t = fetch("$n.txt", 100_000, 8) // return "offline\n$have";
	my $head = 'KITSUNE-' . uc($n) . ' 1';
	return "program\n$have" unless $t =~ /\A$head\nchecked (\d{4}-\d\d-\d\d)\n(?:$lline{$n}\n)+\z/;
	my $at = $1; my ($mine) = $have =~ /^checked (\S+)/m;
	return $at lt ($mine // '') ? "program\n$have" : "github\n$t";
}
# RepeaterBook and RadioReference, only when the page asks, with the person's own login. What is secret goes to curl through a pipe: on its command
# line other programs could see it. Never a redirect: it could take the login to another place. Nothing that comes back is kept
my $rburl = !$mac && $ENV{KITSUNE_RB} || 'https://www.repeaterbook.com/api/export.php';	# tests
my $rrurl = !$mac && $ENV{KITSUNE_RR} || 'https://api.radioreference.com/soap2/index.php';
my $hamurl = !$mac && $ENV{KITSUNE_HAM} || 'https://api.hamdb.org';
my $keys = "$support/logins.txt";
our $hop = 0;	# only for a question without a login: follow the site if it has moved
sub site {	# gives back the status and the answer
	my ($url, $post, @head) = @_;
	my $q = sub { my $s = $_[0]; $s =~ s/([\\"])/\\$1/g; $s =~ s/\n/\\n/g; $s =~ s/[\x00-\x1f]//g; return qq("$s") };
	my $cfg = 'url = ' . $q->($url) . "\n" . join('', map { 'header = ' . $q->($_) . "\n" } @head) . (defined $post ? 'data-raw = ' . $q->($post) . "\n" : '');
	my ($in, $out);
	my $pid = eval { open2($out, $in, $mac ? '/usr/bin/curl' : 'curl', '--disable', qw(--silent --connect-timeout 10 --max-time 60 --max-filesize 20000000),
		'--proto', $url =~ /^https:/ ? '=https' : '=http', ($hop ? ('--location', '--max-redirs', 3) : ()), '--write-out', '\n%{http_code}', '--config', '-') } or return (0, '');
	print {$in} $cfg;
	close $in;
	binmode $out;
	$cfg = do { local $/; <$out> } // '';
	close $out;
	waitpid $pid, 0;
	return (0, '') unless $cfg =~ s/\n(\d{3})\z//;
	return ($1 + 0, $cfg);
}
# A call sign, from the free callbook HamDB.org: https://hamdb.org/api. Only the call sign is sent
sub callsign {
	my ($c, $call) = @_;
	return fail($c, 'A call sign has letters and digits, such as W1AW.') unless $call =~ /^(?=.*\d)(?=.*[A-Z])[A-Z\d]{3,10}$/;
	local $hop = 1;
	my ($s, $d) = site("$hamurl/$call/json/KITSUNE-CPS", undef, "User-Agent: KITSUNE-CPS/$mine (+https://github.com/DarthShibas/KITSUNE-RT-4D)", 'Accept: application/json');
	return reply($c, '200 OK', 'application/json', $d) if $s == 200 && $d =~ /^\s*\{/;
	return fail($c, $s ? "HamDB.org didn't give an answer ($s). Try again later." : "Couldn't reach HamDB.org. Check the internet connection and try again.");
}
sub repeaterbook {
	my ($c, $q, $body) = @_;
	my ($token, $agent) = split /\n/, $body;
	my %a = map { $_ => arg($q, $_) } qw(lat lng dist);
	return fail($c, 'A place and a distance are needed.') if grep { !/^-?\d{1,3}(?:\.\d{1,6})?$/ } values %a;
	return fail($c, 'Enter the token and the name of the program as RepeaterBook has them.') unless ($token // '') =~ /^[\w.-]{8,200}$/ && ($agent // '') =~ /^[\x20-\x7e]{8,200}$/;
	my ($s, $d) = site("$rburl?" . (arg($q, 'gmrs') ? 'stype=gmrs&' : '') . "qtype=prox&lat=$a{lat}&lng=$a{lng}&dist=$a{dist}&dunit=m", undef, "X-RB-App-Token: $token", "User-Agent: $agent", 'Accept: application/json');
	return reply($c, '200 OK', 'application/json', $d) if $s == 200 && $d =~ /^\s*[\{\[]/;
	my ($e) = $d =~ /"error_code"\s*:\s*"(\w+)"/;
	$e //= '';
	return fail($c, $s == 0 ? "Couldn't reach RepeaterBook. Check the internet connection and try again."
		: $e eq 'ua_mismatch' ? 'RepeaterBook knows this token, but not with this name of the program. It must be exactly the one they approved.'
		: $e eq 'response_outside_agreement' || $s == 422 ? 'That is more than RepeaterBook gives this program at once. Try a shorter distance.'
		: $e eq 'rate_limited' || $s == 429 ? 'RepeaterBook asks to wait. Try again in some minutes.'
		: $s == 401 || $s == 403 ? 'RepeaterBook doesn\'t accept this token' . ($e ? " ($e)" : '') . '. Look at your API Apps page there.'
		: "RepeaterBook didn't give a list (" . ($e || $s) . '). Try again later.');
}
my %rrcall = (getUserData => '', getMode => 'mode', getZipcodeInfo => 'zipcode', getCountyInfo => 'ctid', getStateInfo => 'stid', getAgencyInfo => 'aid', getSubcatFreqs => 'scid');
sub radioreference {
	my ($c, $q, $body) = @_;
	my ($m, $n) = (arg($q, 'm'), arg($q, 'n'));
	return fail($c, 'No such question.') unless exists $rrcall{$m} && $n =~ /^\d{0,9}$/ && (length $n || !$rrcall{$m});
	my ($user, $pass, $app) = map { my $s = $_; $s =~ s/&/&amp;/g; $s =~ s/</&lt;/g; $s =~ s/>/&gt;/g; $s } split /\n/, $body;
	return fail($c, 'Enter your user name, your password and the app key.') unless length($user // '') && length($pass // '') && ($app // '') =~ /^[\w-]{4,80}$/;
	my $type = $m eq 'getMode' ? 'string' : 'int';
	my ($s, $d) = site($rrurl, '<?xml version="1.0" encoding="utf-8"?><SOAP-ENV:Envelope xmlns:SOAP-ENV="http://schemas.xmlsoap.org/soap/envelope/" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:tns="http://api.radioreference.com/soap2" SOAP-ENV:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><SOAP-ENV:Body>'
		. "<tns:$m>" . ($rrcall{$m} ? qq(<$rrcall{$m} xsi:type="xsd:$type">$n</$rrcall{$m}>) : '')
		. qq(<authInfo xsi:type="tns:authInfo"><username xsi:type="xsd:string">$user</username><password xsi:type="xsd:string">$pass</password><appKey xsi:type="xsd:string">$app</appKey><version xsi:type="xsd:string">18</version><style xsi:type="xsd:string">doc</style></authInfo></tns:$m></SOAP-ENV:Body></SOAP-ENV:Envelope>),
		'Content-Type: text/xml; charset=utf-8', qq(SOAPAction: "http://api.radioreference.com/soap2#$m"), "User-Agent: KITSUNE-CPS/$mine (+https://github.com/DarthShibas/KITSUNE-RT-4D)", 'Expect:');
	return fail($c, "Couldn't reach RadioReference. Check the internet connection and try again.") if $s == 0;
	return fail($c, "RadioReference didn't answer as expected ($s). Try again later.") unless $d =~ /<(?:[\w-]+:)?Envelope\b/;
	return reply($c, '200 OK', $d =~ /\A[^>]*encoding="ISO-8859-1"/i ? 'text/xml; charset=iso-8859-1' : 'text/xml; charset=utf-8', $d);
}
# What the page remembers for next time: the app key, the token, the names. Not the password. Only this user of the Mac can read the file
sub logins {
	return slurp($keys) // '' unless length $_[0];
	return '' unless length $_[0] < 2000 && $_[0] !~ /[^\x20-\x7e\n]/;
	eval { make_path($support); 1 };
	my $old = umask 077;
	unlink $keys;
	spew($keys, $_[0]);
	umask $old;
	return '';
}
# Is a firmware file one that was published? By its checksum, in the list that came with the program, then in the newest one on GitHub.
# Gives back its name, nothing, or ? when it isn't in the first and the second couldn't be had
sub published {
	my $h = Digest::SHA::sha256_hex($_[0]);
	my $t = slurp("$dir/firmware/published.txt") // '';
	return $1 if $t =~ /^$h ([A-Za-z0-9][\w.-]*\.bin)$/m;
	$t = fetch('firmware/published.txt', 200_000, 8) // return '?';
	return $t !~ /\AKITSUNE-PUBLISHED 1\n/ ? '?' : $t =~ /^$h ([A-Za-z0-9][\w.-]*\.bin)$/m ? $1 : '';
}

# Gets the new version, checks every file, and puts it in place in one step. Gives back an error, or nothing.
sub update {
	my $t = news(20) // return "Couldn't reach GitHub, or it had no update information. Check the internet connection and try again.";
	my ($v, $file, $size, $sum) = $t =~ /^version (\S+)\nbundle (\S+) (\d+) (\S+)$/m;
	return 'This is already the newest version.' unless newer($v, $mine);
	return 'The update is not what was announced. Nothing was changed.' if $size > 15_000_000 || $file =~ /^\./;
	my $b = fetch($file, $size, 180) // return "The download didn't finish. Nothing was changed; try again in a few minutes.";
	return "The download doesn't match its checksum, so it was thrown away. Nothing was changed; try again in a few minutes."
		unless length $b == $size && Digest::SHA::sha256_hex($b) eq $sum;
	my $e = index $b, "\n\n";
	return 'The update is damaged. Nothing was changed.' if $e < 0;
	my ($at, $tmp, $err) = ($e + 2, "$support/.new", '');
	remove_tree($tmp);
	for my $l (split /\n/, substr $b, 0, $e) {
		my ($h, $n, $p) = $l =~ m{^([0-9a-f]{64}) (\d+) ((?:(?:radios|firmware)/)?[A-Za-z0-9][A-Za-z0-9 ._-]*)$} or do { $err = 'a name'; last };
		my $d = substr $b, $at, $n;
		$at += $n;
		if (length $d != $n || Digest::SHA::sha256_hex($d) ne $h) { $err = $p; last }
		eval { make_path(dirname("$tmp/$p")); 1 } && spew("$tmp/$p", $d) or do { $err = "$p: $!"; last };
	}
	$err ||= 'its length' if $at != length $b;
	$err ||= 'its version' if version($tmp) ne $v;
	$err ||= 'its helper' if !$err && system($^X, '-c', "$tmp/server.pl") != 0;
	if (!$err) { remove_tree("$support/$v"); rename $tmp, "$support/$v" or $err = "$!" }
	if ($err) { remove_tree($tmp); return "The update couldn't be installed ($err). Nothing was changed." }
	return '';
}

my $key = $ENV{KITSUNE_KEY} // '';	# after an update, the new helper goes on for the same page
my $lport = $key =~ /^[0-9a-f]{32}$/ ? int($ENV{KITSUNE_LPORT} || 0) : 0;
delete @ENV{qw(KITSUNE_KEY KITSUNE_LPORT)};
if (!$lport && open my $r, '<:raw', '/dev/urandom') { read $r, my $b, 16; $key = unpack 'H*', $b; close $r }
die "no random source\n" unless length $key == 32;

my $srv = IO::Socket::INET->new(LocalAddr => '127.0.0.1', LocalPort => $lport, Proto => 'tcp', Listen => 16, ReuseAddr => 1)
	or die "cannot listen: $!\n";
my $port = $srv->sockport;
my $url = "http://127.0.0.1:$port/?k=$key";
$SIG{PIPE} = 'IGNORE';
if ($lport) { }
elsif ($ENV{KITSUNE_NO_OPEN}) { $| = 1; print "$url\n" } else { system('/usr/bin/open', $url) }

my ($fd, $openname) = (undef, '');

sub ports {
	my @p = $mac ? grep { !/Bluetooth|debug-console|wlan-debug|usbmodem.*iPhone/i } glob('/dev/cu.*') : split /:/, ($ENV{KITSUNE_PORTS} || '');
	# USB serial adapters first
	return sort { ($b =~ /usb|wch|SLAB|serial/i) <=> ($a =~ /usb|wch|SLAB|serial/i) || $a cmp $b } @p;
}

# Memory cards of radios that keep a backup of themselves on one: the file, in its place on the card. Only these files are ever read or changed
my $cardroot = $mac ? '/Volumes' : ($ENV{KITSUNE_CARDS} || '/tmp/kitsune-cards');
sub cards {
	opendir my $d, $cardroot or return ();
	my @c = grep { -f $_ } map { "$cardroot/$_/FT5D/BACKUP/BACKUP.dat" } sort grep { !/^\./ && !-l "$cardroot/$_" } readdir $d;
	closedir $d;
	return @c;
}
my $denied = "macOS didn't let KITSUNE CPS use the card. In System Settings, open Privacy & Security, Files and Folders, and allow Removable Volumes for KITSUNE CPS, or start again and choose the file yourself.";
sub cardput {	# over the old one, in its place, and read back. Gives back an error, or nothing
	my ($f, $b) = @_;
	open my $h, '+<:raw', $f or return $!{EROFS} ? 'The card is write protected. Slide the lock on its adapter back.' : $!{EPERM} || $!{EACCES} ? $denied : "Couldn't change the file on the card: $!";
	return 'The file on the card has another size than what should go there. Nothing was changed.' if -s $h != length $b;
	my $ok = print {$h} $b;
	$ok &&= $h->flush && $h->sync;
	my $e = "$!";
	close $h or $ok = 0;
	return $ok && (slurp($f) // '') eq $b ? '' : "The card didn't take the file ($e), so BACKUP.dat on it can't be used now. Make a new backup on the radio. The radio itself wasn't changed.";
}

sub ser_close { if (defined $fd) { POSIX::close($fd); undef $fd; $openname = '' } }

sub ser_open {
	my ($name, $baud) = @_;
	ser_close();
	return "That port isn't there any more. Plug the cable in and refresh the list." unless grep { $_ eq $name } ports();
	$fd = POSIX::open($name, O_RDWR | O_NOCTTY | O_NONBLOCK);
	return "Couldn't open $name: $!" unless defined $fd;
	my $t = POSIX::Termios->new;
	unless ($t->getattr($fd)) { my $e = "$!"; ser_close(); return "Not a serial port: $e" }
	my $sp = $mac ? $baud : { 115200 => 0010002, 57600 => 0010001, 38400 => 0000017, 19200 => 0000016, 9600 => 0000015 }->{$baud};	# the BSD speeds are the plain numbers
	$t->setiflag(0); $t->setoflag(0); $t->setlflag(0);
	$t->setcflag(POSIX::CS8() | POSIX::CREAD() | POSIX::CLOCAL());	# 8N1, no flow control
	$t->setcc(POSIX::VMIN(), 0); $t->setcc(POSIX::VTIME(), 0);
	$t->setispeed($sp); $t->setospeed($sp);
	unless ($t->setattr($fd, POSIX::TCSANOW())) { my $e = "$!"; ser_close(); return "Couldn't set the port up: $e" }
	POSIX::tcflush($fd, POSIX::TCIOFLUSH());
	$openname = $name;
	return '';
}

# Send, then collect exactly n bytes or what came before the time ran out
sub ser_xfer {
	my ($out, $n, $ms, $flush) = @_;
	return (undef, 'The cable is not open.') unless defined $fd;
	POSIX::tcflush($fd, POSIX::TCIFLUSH()) if $flush;
	my $end = time + 5;
	while (length $out) {
		my $w = '';
		vec($w, $fd, 1) = 1;
		select(undef, $w, undef, 0.2);
		my $k = POSIX::write($fd, $out, length($out) > 256 ? 256 : length $out);
		if (defined $k && $k > 0) { substr($out, 0, $k) = ''; $end = time + 5 }
		elsif (!defined $k && !$!{EAGAIN} && !$!{EINTR}) { my $e = "$!"; ser_close(); return (undef, "The cable stopped working: $e") }
		if (time > $end) { return (undef, 'The cable takes no data.') }
	}
	my $in = '';
	$end = time + $ms / 1000;
	while (length($in) < $n) {
		my $left = $end - time;
		last if $left <= 0;
		my $r = '';
		vec($r, $fd, 1) = 1;
		next unless select($r, undef, undef, $left > 0.2 ? 0.2 : $left);
		my $k = POSIX::read($fd, my $b, $n - length $in);
		if (!defined $k) {
			next if $!{EAGAIN} || $!{EINTR};
			my $e = "$!"; ser_close(); return (undef, "The cable stopped working: $e");
		}
		if ($k == 0) { sleep 0.01; next }
		$in .= substr($b, 0, $k);
		$end = time + $ms / 1000 if $n > 1;		# a long answer keeps its time as long as it flows
	}
	return ($in, '');
}

sub reply {
	my ($c, $code, $type, $body) = @_;
	my $h = "HTTP/1.1 $code\r\nContent-Type: $type\r\nContent-Length: " . length($body) .
		"\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nReferrer-Policy: no-referrer\r\n" .
		"Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'\r\nConnection: keep-alive\r\n\r\n";
	my $d = $h . $body;
	while (length $d) { my $k = syswrite $c, $d; last unless defined $k; substr($d, 0, $k) = '' }
}
sub fail { reply($_[0], '409 Conflict', 'text/plain; charset=utf-8', $_[1]) }

sub arg { my ($q, $n) = @_; return '' unless $q =~ /(?:^|&)\Q$n\E=([^&]*)/; my $v = $1; $v =~ s/%([0-9A-Fa-f]{2})/chr hex $1/ge; return $v }

# The page, with every radio in radios/ put into it
sub page {
	my $p = slurp("$dir/index.html") // return 'missing page';
	my $r = join '', map { "<script>\n" . (slurp($_) // '') . "</script>\n" } sort(dir_js());
	$p =~ s/<!--RADIOS-->/$r/;
	return $p;
}
sub dir_js { opendir my $d, "$dir/radios" or return (); my @f = map { "$dir/radios/$_" } grep { /^[\w-]+\.js$/ } readdir $d; closedir $d; return @f }

my $last = time;	# the page was heard from
my $bye = 0;

sub handle {
	my ($c, $method, $path, $q, $host, $body) = @_;
	return reply($c, '403 Forbidden', 'text/plain', 'no') unless $host eq "127.0.0.1:$port" && arg($q, 'k') eq $key;
	$last = time;
	if ($path eq '/bye') { $bye = time + 4; return reply($c, '200 OK', 'text/plain', '') }
	$bye = 0;
	if ($method eq 'GET' && $path eq '/') { return reply($c, '200 OK', 'text/html; charset=utf-8', page()) }
	return reply($c, '405 Method Not Allowed', 'text/plain', '') unless $method eq 'POST';
	if ($path eq '/ping') { return reply($c, '200 OK', 'text/plain', 'ok') }
	if ($path eq '/firmware') { my $n = arg($q, 'f'); my $f = $n =~ /^[A-Za-z0-9][A-Za-z0-9 ._-]*\.bin$/ ? slurp("$dir/firmware/$n") // slurp("$fwdir/$n") : undef; return defined $f ? reply($c, '200 OK', 'application/octet-stream', $f) : fail($c, 'The firmware file is missing from the app.') }
	if ($path eq '/ready') {	# the page works: the versions before the one before aren't needed any more
		if (-e "$dir/tries") { spew("$dir/tries", 0); my (undef, @old) = grep { newer($mine, $_) } versions(); remove_tree("$support/$_") for @old }
		# The page sends its list of radio firmware, kept for the next version. After an update, once: "new" and the list from before
		my $was = slurp("$support/firmware.txt") // '';
		my $first = -e "$dir/tries" && !-e "$dir/shown" && spew("$dir/shown", 1);
		eval { make_path($support); 1 } && spew("$support/firmware.txt", $body) if length $body && length $body < 5000 && $body ne $was;
		return reply($c, '200 OK', 'text/plain; charset=utf-8', $first ? "new\n$was" : '');
	}
	if ($path eq '/users') { my $u = userlist(); $last = time; return defined $u ? reply($c, '200 OK', 'text/csv; charset=utf-8', $u) : fail($c, "Couldn't get the list from RadioID.net. Check the internet connection and try again, or download user.csv from radioid.net/database/dumps yourself and choose Use a file.") }
	if ($path eq '/news') { my $t = news(6); return defined $t ? reply($c, '200 OK', 'text/plain; charset=utf-8', $t) : fail($c, "Couldn't reach GitHub. Check the internet connection and try again.") }
	if ($path eq '/update') {
		return fail($c, 'The cable is in use.') if defined $fd;
		my $e = update();
		return $e ? fail($c, $e) : reply($c, '200 OK', 'text/plain', '');
	}
	if ($path eq '/fwnews') { my $t = fwnews(8); return defined $t ? reply($c, '200 OK', 'text/plain; charset=utf-8', $t) : fail($c, "Couldn't reach GitHub. Check the internet connection and try again.") }
	if ($path eq '/fwhave') { return reply($c, '200 OK', 'text/plain; charset=utf-8', fwhave()) }
	if ($path eq '/fwget') { my $e = fwget(arg($q, 'id')); return $e ? fail($c, $e) : reply($c, '200 OK', 'text/plain', '') }
	if ($path eq '/list') { my $n = arg($q, 'f'); return exists $lline{$n} ? reply($c, '200 OK', 'text/plain; charset=utf-8', list($n, arg($q, 'new'))) : fail($c, 'No such list.') }
	if ($path =~ m{^/(zips|weather)$}) { return reply($c, '200 OK', 'text/plain; charset=utf-8', slurp("$dir/$1.txt") // '') }
	if ($path eq '/ham') { callsign($c, arg($q, 'call')); $last = time; return }
	if ($path eq '/rb') { repeaterbook($c, $q, $body); $last = time; return }
	if ($path eq '/rr') { radioreference($c, $q, $body); $last = time; return }
	if ($path eq '/logins') { return reply($c, '200 OK', 'text/plain; charset=utf-8', logins($body)) }
	if ($path eq '/radios') {	# which firmware is on which radio, as the page knows it
		eval { make_path($support); 1 } && spew("$support/radios.txt", $body) if length $body < 500 && $body =~ /\A(?:\w+ [\x20-\x7e]{1,40}\n)+\z/;
		return reply($c, '200 OK', 'text/plain; charset=utf-8', slurp("$support/radios.txt") // '');
	}
	if ($path eq '/published') { my $n = published($body); $last = time; return reply($c, '200 OK', 'text/plain', $n) }
	if ($path eq '/restart') {
		return fail($c, 'The cable is in use.') if defined $fd;
		reply($c, '200 OK', 'text/plain', '');
		my ($n) = grep { newer($_, $mine) } versions();
		return unless defined $n;
		spew("$support/$n/tries", 1);
		close $c; close $srv;
		@ENV{qw(KITSUNE_KEY KITSUNE_LPORT KITSUNE_CHILD)} = ($key, $port, 1);
		exec { $^X } $^X, "$support/$n/server.pl";
	}
	if ($path eq '/ports') { return reply($c, '200 OK', 'text/plain', join("\n", ports())) }
	if ($path eq '/cards') { return reply($c, '200 OK', 'text/plain; charset=utf-8', join("\n", cards())) }
	if ($path eq '/card' || $path eq '/cardput') {
		my ($f) = grep { $_ eq arg($q, 'name') } cards();
		return fail($c, "The card isn't there any more. Put it in again and start over.") unless defined $f;
		if ($path eq '/cardput') { my $e = cardput($f, $body); return $e ? fail($c, $e) : reply($c, '200 OK', 'text/plain', '') }
		return fail($c, 'That file is too long.') if -s $f > 5_000_000;
		my $b = slurp($f);
		return defined $b ? reply($c, '200 OK', 'application/octet-stream', $b) : fail($c, $denied);
	}
	if ($path eq '/open') { my $b = arg($q, 'baud') =~ /^(9600|19200|38400|57600)$/ ? $1 : 115200; my $e = ser_open(arg($q, 'port'), $b); return $e ? fail($c, $e) : reply($c, '200 OK', 'text/plain', '') }
	if ($path eq '/close') { ser_close(); return reply($c, '200 OK', 'text/plain', '') }
	if ($path eq '/xfer') {
		my ($n, $ms) = (int(arg($q, 'n') || 0), int(arg($q, 'ms') || 1000));
		return fail($c, 'bad request') if $n < 0 || $n > 70000 || $ms < 1 || $ms > 60000;
		my ($in, $e) = ser_xfer($body, $n, $ms, arg($q, 'f'));
		return defined $in ? reply($c, '200 OK', 'application/octet-stream', $in) : fail($c, $e);
	}
	if ($path eq '/backup') {	# a copy of what was on the radio, before anything is written to it
		my $name = arg($q, 'name');
		return fail($c, 'bad name') unless $name =~ /^[A-Za-z0-9 ._-]{1,80}$/ && $name !~ /^\./;
		eval { make_path($store); 1 } or return fail($c, "Couldn't make the backup folder.");
		open my $h, '>:raw', "$store/$name" or return fail($c, "Couldn't save the backup: $!");
		print {$h} $body; close $h or return fail($c, "Couldn't save the backup: $!");
		return reply($c, '200 OK', 'text/plain', "$store/$name");
	}
	if ($path eq '/backups') {	# their names, the newest first
		opendir my $d, $store or return reply($c, '200 OK', 'text/plain', '');
		my %t = map { $_ => (stat "$store/$_")[9] // 0 } grep { /^[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}$/ && -f "$store/$_" } readdir $d;
		return reply($c, '200 OK', 'text/plain', join("\n", map { (-s "$store/$_" || 0) . " $_" } sort { $t{$b} <=> $t{$a} || $b cmp $a } keys %t));
	}
	if ($path eq '/restore') {	# one of them, for the page to open
		my $name = arg($q, 'name');
		return fail($c, 'bad name') unless $name =~ /^[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}$/ && -f "$store/$name";
		my $b = slurp("$store/$name") // return fail($c, "Couldn't open the backup.");
		return reply($c, '200 OK', 'application/octet-stream', $b);
	}
	if ($path eq '/folder') { make_path($store); system('/usr/bin/open', $store) if $mac; return reply($c, '200 OK', 'text/plain', '') }
	if ($path eq '/quit') { reply($c, '200 OK', 'text/plain', ''); ser_close(); exit 0 }
	return reply($c, '404 Not Found', 'text/plain', '');
}

my $sel = IO::Select->new($srv);
my %buf;
my ($idle, $seen) = (0, 0);
while (1) {
	for my $s ($sel->can_read(1)) {
		if ($s == $srv) { my $c = $srv->accept or next; $c->autoflush(1); $sel->add($c); $buf{$c} = ''; next }
		my $k = sysread $s, my $d, 65536;
		if (!$k) { $sel->remove($s); delete $buf{$s}; close $s; next }
		$buf{$s} .= $d;
		while (defined $buf{$s} && $buf{$s} =~ /^(.*?)\r\n\r\n/s) {
			my $head = $1; my $hl = length($head) + 4;
			my $len = $head =~ /^Content-Length:\s*(\d+)/mi ? $1 : 0;
			if ($len > 20_000_000 || $hl > 65536) { $sel->remove($s); delete $buf{$s}; close $s; last }
			last if length $buf{$s} < $hl + $len;
			my $body = substr $buf{$s}, $hl, $len;
			substr($buf{$s}, 0, $hl + $len) = '';
			my ($m, $u) = $head =~ m{^(\S+) (\S+) HTTP/1};
			my ($host) = $head =~ /^Host:\s*(\S+)/mi;
			unless (defined $u) { $sel->remove($s); delete $buf{$s}; close $s; last }
			my ($p, $q) = split /\?/, $u, 2;
			handle($s, $m, $p, $q // '', $host // '', $body);
		}
	}
	$idle = 0 if $last > $seen; $seen = $last;
	exit 0 if ($bye && time > $bye) || ++$idle > 900;	# the page was closed, or its tab is long gone (loops, not clock: a Mac may sleep)
}
