# qrclone
Simple TUI for rclone

This is a (sort of) TUI for using `rclone` in a terminal without needing to write anything. I use the terminal and SSH quite often, even from my tablet and mobile phone, so I find this very convenient.

Only need the Python module `questionary` which apparently does not have any dependency, at least none which is not included in a standard Python installation.

You need to have `rclone` installed and configured, as the script relies on its executable.

Most of the storage services I access provide a command-line tool, but they usually require typing file and directory names. The "ncdu" utility included with "rclone" is usefull but it is read-only.

If anyone looking at the script thinks it is "vibe code" I’d actually be quite flattered!

You can walk the directory tree and upload/download/delete ONE file at a time.

Actions are syncronous and there is no progress indicator so it seems to be frozen when the actions take their time.

I have uploaded it to GitHub. I write programs for my own personal use but I’m not a developer, and I don’t use Git, so you won’t see a history of commits there.

The text strings are currently in English and Spanish, but it’s easy to see how to add another language. If anyone translates the 21 text strings into a different language and sends them to me, I will include them for other users who might be interested.

Since Windows accepts the forward slash (`/`) as a path separator, I’ve used that exclusively throughout the script.

Just make sure to update the initial language variable and the rclone executable name variable.
