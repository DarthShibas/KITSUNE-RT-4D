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
use POSIX ();
use Fcntl qw(O_RDWR O_NOCTTY O_NONBLOCK);
use File::Basename qw(dirname);
use File::Path qw(make_path);
use Time::HiRes qw(time sleep);

my $dir = dirname(__FILE__);
my $mac = $^O eq 'darwin';
my $store = $mac ? "$ENV{HOME}/Library/Application Support/KITSUNE CPS/Backups" : ($ENV{KITSUNE_STORE} || "/tmp/kitsune-backups");
my $key = '';
if (open my $r, '<:raw', '/dev/urandom') { read $r, my $b, 16; $key = unpack 'H*', $b; close $r }
die "no random source\n" unless length $key == 32;

my $srv = IO::Socket::INET->new(LocalAddr => '127.0.0.1', LocalPort => 0, Proto => 'tcp', Listen => 16, ReuseAddr => 1)
	or die "cannot listen: $!\n";
my $port = $srv->sockport;
my $url = "http://127.0.0.1:$port/?k=$key";
$SIG{PIPE} = 'IGNORE';
if ($ENV{KITSUNE_NO_OPEN}) { $| = 1; print "$url\n" } else { system('/usr/bin/open', $url) }

my ($fd, $openname) = (undef, '');

sub ports {
	my @p = $mac ? grep { !/Bluetooth|debug-console|wlan-debug|usbmodem.*iPhone/i } glob('/dev/cu.*') : split /:/, ($ENV{KITSUNE_PORTS} || '');
	# USB serial adapters first
	return sort { ($b =~ /usb|wch|SLAB|serial/i) <=> ($a =~ /usb|wch|SLAB|serial/i) || $a cmp $b } @p;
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
	my $sp = $mac ? $baud : { 115200 => 0010002, 38400 => 0000017 }->{$baud};	# the BSD speeds are the plain numbers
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

sub slurp { my $f = shift; open my $h, '<:raw', $f or return undef; local $/; my $d = <$h>; close $h; return $d }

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
	if ($path eq '/firmware') { my $n = arg($q, 'f'); my $f = $n =~ /^[A-Za-z0-9][A-Za-z0-9 ._-]*\.bin$/ ? slurp("$dir/firmware/$n") : undef; return defined $f ? reply($c, '200 OK', 'application/octet-stream', $f) : fail($c, 'The firmware file is missing from the app.') }
	if ($path eq '/ports') { return reply($c, '200 OK', 'text/plain', join("\n", ports())) }
	if ($path eq '/open') { my $b = arg($q, 'baud') eq '38400' ? 38400 : 115200; my $e = ser_open(arg($q, 'port'), $b); return $e ? fail($c, $e) : reply($c, '200 OK', 'text/plain', '') }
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
