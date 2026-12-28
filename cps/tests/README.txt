How the program was tested, kept for reference. The paths are those of the test machine, and the radio memory images
and factory loaders the scripts use are not included: they belong to Radtel or hold somebody's own data.
ui2.py: the page with files of both radios. e2e.py: RT-4D over an emulated cable. e890.py, race.py: RT-890.
emu890.c: the RT-890 emulator. The RT-4D one is source/tools-kitsune/emu4d.c.

update.py: the Update button against a local copy of update/, with good and damaged updates.
e4d.py: RT-4D with KITSUNE v2.25, settings included (e4d.py <work folder> <emulator> <firmware> <memory image>).
set752.py: the RT-752's Settings page against MIKA in the emulator.
sounds.py: startup beep, key beep and voice prompts on every radio's Settings page.
radiocheck.py: Check radio, every radio with its real firmware against every radio's page. fwfeed.py: firmware without a new version
of the program, and an install with the check before it.
fm.py: the FM memory page on every radio. fmcsv.py: its Export CSV and Import CSV, from every radio into every other.
allow.py: receive only or not for each channel of the RT-752, and the menu numbers.
gmrs.py: the GMRS channels and the transmit rule on every radio.
allzone.py: zones on the RT-4D: Write radio leaves the old "All channels" zones out.
users4d.py: the DMR user list, from a made-up user.csv (users_made.py <how many> <file>) into the emulated radio.
uv60d_kitsune.py: the UV60D's Zones, Settings and Buttons pages against KITSUNE itself in its emulator.
uv13pro.py: the UV-13 Pro against a simulated one (radio_uv13pro.py), with faults (uv13pro.py radio.img ...).
same.py: what every radio must have the same, against each firmware in its emulator: standard buttons, 40 FM stations, names and
order of the settings; then changes to the radio and back.
ptt.py: the update mode with PTT on the RT-890 and RT-752, through the Install button. mcu752.py: program memory for the RT-752's emulator.
