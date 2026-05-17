# -*- coding: utf-8 -*-
"""
Example configuration for the Luoyang housing workflow.

Copy this file to config.py for local runs and fill in your own database
credentials. The public repository intentionally does not include config.py.
"""

import os

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "luoyang_house"),
    "charset": "utf8mb4",
}

CRAWLER_CONFIG = {
    "base_url": "https://luoyang.ke.com/ershoufang/",
    "timeout": 30,
    "retry_times": 3,
    "delay_range": (1, 3),
    "max_pages": 10,
}

LUOYANG_DISTRICTS = [
    "luolongqu",
    "xigongqu",
    "laochengqu",
    "jianxiqu",
    "chanhehuizuqu",
    "jiliqu",
]

OUTPUT_DIR = "./output"
