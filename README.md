# Minecraft Self-Whitelisting

This is a simple Python script for players to whitelist themselves on a
Minecraft server without needing an operator to do it, such as with a Google
Form. The primary use-case is a player submitting their usernames to a Google
Form and then getting automatically whitelisted.

The advantage of this approach is that it is very simple, and does not require
the server to have a mod or plugin, nor does it require complicated code to
authenticate to the form or the players.

## How it works

It works by downloading a CSV from a URL, grabbing the usernames from a
specific column, checking which new usernames need to be whitelisted, and
sending the whitelist commands to the server accordingly.

The URL, column index, command, and even the separator are configurable in
`config.json` (see below).

This script will have to be run periodically. I recommend running it every 30
seconds or 1 minute.

## Configuration

This is an example `config.json`:

```json
{
    "url": "<insert URL here>",
    "separator": ",",
    "column": 0,
    "command": "echo whitelist {}",
    "whitelist_file": "whitelist.json"
}
```

- `url`: The URL of the form to download.
- `separator`: The separator used in CSV. For example, if using TSV, change
  this to `"\t"`.
- `column`: The column index of usernames to fetch.
- `command`: The shell command to run that gets sent to the server to actually
  whitelist new players. Will be highly dependent on your specific server setup.
- `whitelist_file`: The Minecraft whitelist file to read from. You most likely
  do not need to change this.

## Example Setup (Google Forms)

1. Create a Google Form that accepts usernames.
2. Link the responses to a Google Sheet. Publish the Google Sheet (it needs to
   be published for the script to work).
3. Download `whitelist.py` and `config.json`, and place it in the server folder
   (the same folder that contains `whitelist.json`).
4. Configure the URL in `config.json` by copying the Sheet URL, then appending
   `/export?format=csv` after the Sheet ID.

   For example, if the URL is:

   ```
   https://docs.google.com/spreadsheets/d/1MM9R6gKTRlObnoKUV0Rwi2VKsuakyyx8rG7lXOD8vCw/edit?usp=sharing
   ```

   Then you should change it to:

   ```
   https://docs.google.com/spreadsheets/d/1MM9R6gKTRlObnoKUV0Rwi2VKsuakyyx8rG7lXOD8vCw/export?format=csv
   ```
5. Configure the rest of `config.json` as needed. The `command` is highly
   dependent on your specific server setup, but keep in mind that `{}` will be 
   replaced with a username. For example, on the default 
   DigitalOcean Minecraft droplet image, it would be:

   ```
   screen -p 0 -S minecraft -X eval 'stuff "whitelist add {}"\\015'
   ```
6. Set up a periodic job to invoke the script (e.g. `python whitelist.py`) every
   30 seconds, 1 minute, or whatever period you want. This will depend on your
   server setup but it can be a cronjob or even a systemd unit timer.

   Example systemd timer files:

   - `whitelist.service`:

   ```ini
   [Unit]
   Description=Whitelist

   [Service]
   ExecStart=/usr/bin/python3 /path/to/whitelist.py
   ```

   - `whitelist.timer`:

   ```ini
   [Unit]
   Description=Run whitelist every 30 seconds

   [Timer]
   OnBootSec=30sec
   OnUnitActiveSec=30sec
   Persistent=true

   [Install]
   WantedBy=multi-user.target
   ```

   Make sure to do `systemctl start whitelist.timer` in a root shell.
