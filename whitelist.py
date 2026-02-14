# SPDX-License-Identifier: MIT

import csv
import json
import os
import urllib.request
from io import StringIO
from typing import TypedDict


class Config(TypedDict):
    url: str
    column: int
    separator: str
    command: str
    whitelist_file: str

class Player(TypedDict):
    uuid: str
    name: str


def read_config() -> Config:
    with open('config.json', 'r') as file:
        config: Config = json.load(file)
    return config

def read_whitelist(filepath: str) -> list[str]:
    with open(filepath, 'r') as file:
        whitelist: list[Player] = json.load(file)

    flattened = [player['name'] for player in whitelist]
    return flattened


def main() -> None:
    config = read_config()

    whitelist_path = config.get('whitelist_file', 'whitelist.json')
    whitelist = read_whitelist(whitelist_path)

    with urllib.request.urlopen(config['url']) as response:
        body: bytes = response.read()

    decoded = body.decode()

    reader = csv.reader(StringIO(decoded), delimiter=config['separator'])

    new_players = []
    first = True
    for line in reader:
        if first:
            first = False
            continue

        username = line[config['column']]
        if username not in whitelist:
            new_players.append(username)

    for player in new_players:
        command = config['command'].format(player)
        os.system(command)


if __name__ == '__main__':
    main()
