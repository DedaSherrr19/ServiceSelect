import csv
import sqlite3
from os import makedirs


database_path='sql/ufa_addresses.sqlite3'
addresses_file='data/ufa_addresses.csv'


def initialize_address_catalog():
    rows=[]
    with open(addresses_file,encoding='utf-8',newline='') as source:
        for row in csv.DictReader(source):
            if '/' not in row['house']:
                rows.append((row['street'],row['house'],float(row['x']),float(row['y'])))

    makedirs('sql',exist_ok=True)
    connection=sqlite3.connect(database_path)
    try:
        connection.execute('''
            CREATE TABLE IF NOT EXISTS addresses (
                street TEXT NOT NULL,
                house TEXT NOT NULL,
                x REAL NOT NULL,
                y REAL NOT NULL,
                PRIMARY KEY (street,house)
            )
        ''')
        connection.executemany('''
            INSERT OR IGNORE INTO addresses (street,house,x,y)
            VALUES (?,?,?,?)
        ''',rows)
        connection.commit()
    finally:
        connection.close()


def street_order(street):
    return street.casefold().removeprefix('улица ').replace('ё','е')


def house_order(house):
    digits=''
    for character in house:
        if not character.isdecimal():
            break
        digits+=character
    return int(digits or '0'),house[len(digits):].casefold()


def load_addresses():
    connection=sqlite3.connect(f'file:{database_path}?mode=ro',uri=True)
    try:
        rows=connection.execute("SELECT street,house,x,y FROM addresses WHERE instr(house,'/')=0").fetchall()
    finally:
        connection.close()

    addresses={}
    for street,house,x,y in rows:
        addresses.setdefault(street,{})[house]=(x,y)

    sorted_addresses={}
    for street in sorted(addresses,key=street_order):
        houses=addresses[street]
        sorted_addresses[street]={house:houses[house] for house in sorted(houses,key=house_order)}
    return sorted_addresses
