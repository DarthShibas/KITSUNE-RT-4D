Adding a radio

A radio is one file in this folder. The helper puts every .js file here into the page, in alphabetical order, and the
page's menu lists what they register. The file calls addRadio({...}) once, with:

  id, name, short        for the program, the menu and sentences
  nch, nameLen, modes    channel slots, name length, [[mode, label], ...]
  ext, accept            file extension it saves, extensions it opens
  setWord, tabs          what it calls groups of channels ("Zones"); extra pages as {title: draw(main)}
  startText, startNote, fileHint, how, after, help      texts
  blank() parse(bytes) build(image, fromRadio) summary() a new image; a file to {img, extra} or null; and back
  hasCh getCh setCh delCh swapCh dupCh                  one channel, by slot, from the open image "img"
  sets() picker(name)    groups as [{name, m: [slots]}]; the choice of a group when channels are added. done(put, had) gets their slots, and
                         as a Set the ones that were there before: those stay in the groups they are in
  dmrRows side notes fit names byName                   more rows and remarks for a channel; can it take this one?
  hello(port) bye() readAll(text, from, to)             the cable
  summary, after a file is opened or read; help is a list of [heading, paragraph, ...]
  problems() askWrite() plan(old, how)                  writing: a list of {name, size, write(from, to), good(now)}
  memory {size, unit, read(i), say}                     the full backup; why: another first sentence than "do this once"
  who(port)              is this radio on the cable? {fw: its version or ''}, 'update' in an update mode, another radio's id if the answer was like its, null if not. Writes nothing
  fwOn()                 if the radio tells its version whenever it is connected: that version, after hello(). uv60d.js
  noMid, fresh           the radio has only High and Low; what a new channel is there. nameLen 0: the radio keeps no names
  noFw                   instead of fw: why there is none, as for the UV-13 Pro
  fw {name, file, news, check, write, enter, about, warn, done, back}   firmware; file is in ../firmware. baud if not 115200, steps
                         instead of the three standard ones. news is what is new in this version: ../release_firmware.py writes it.
                         shows says where the radio itself shows its version. about says what the firmware is, without a history: that is in its CHANGELOG.md

A radio with a memory card instead of a cable has card {pick, none, saved}: hello() then gets the file's path on the card, or pick when it is
chosen by hand, readAll() and write() go through /card and /cardput (which files: cards() in ../server.pl), and who isn't needed. ft5d.js is
the example. fixed(c) is for a radio that has no receive only: what to say in its place. low is the lowest frequency if it is under 10 MHz, backExt
the extension of backups if it isn't always ext.

A channel is {name, rx, tx, mode, narrow, rxt, txt, high, mid, scan, perm, ...}: frequencies in 10 Hz units, tones as text
('', '100.0', 'D023N'), perm 1 for receive only. Power is Low, Medium (mid) or High on every radio, and nothing else: 1 W, half
of High, and all the radio has. Copying between radios and CSV files work from that alone.
uv13pro.js is the smallest one to start from; rt890.js is a small one with firmware.

What several radios need is in ../index.html, so that it is there once: page() for a page that keeps its place, keygrid() for the
Buttons page, fmpage() for FM memory, listview() for lists, chirpNotes() and chirpFile() for CHIRP's .img files, slots() and ranges()
for "1-20, 35", DCS, tenc() and tdec() for tones, xf() for the cable, nap() to wait.
