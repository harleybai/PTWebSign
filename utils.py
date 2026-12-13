#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import requests
import re
import os
import time
from datetime import datetime
from urllib.parse import urlparse, unquote

ALLOWED_EXTS = {
    "jpg",
    "jpeg",
    "png",
    "gif",
    "webp",
    "bmp",
    "svg",
    "avif",
    "ico",
    "tiff",
}


def extract_img_name(url: str, default_ext: str = "jpg") -> tuple[str, str]:
    """
    从 URL 中提取安全的图片文件名和扩展名。
    返回 (img_name, img_type)，例如 ("p2937733442", "webp")
    """
    path = urlparse(url).path
    path = unquote(path)
    basename = os.path.basename(path)
    # 拆分文件名和扩展名（用 rsplit 只从右边切一次，避免文件名中含点被误切）
    if "." in basename:
        name_part, ext_part = basename.rsplit(".", 1)
    else:
        name_part, ext_part = basename, ""
    # 清洗文件名：去掉非法字符，合法字符：字母、数字、下划线、连字符、点、中文等
    name_part = re.sub(r'[\\/:*?"<>|\s]+', "_", name_part).strip("._")
    if len(name_part) > 100:
        name_part = name_part[:100]
    if not name_part:
        name_part = str(int(time.time() * 1000))

    ext_part = ext_part.lower()
    if ext_part not in ALLOWED_EXTS:
        ext_part = default_ext
    return name_part, ext_part


def img_download_play_list(url: str) -> str:
    if not url or not url.startswith("http"):
        return url

    img_name, img_type = extract_img_name(url)
    pic = "public/img/" + img_name + "." + img_type
    if os.path.exists(pic):
        return pic
    refer = url
    if "doubanio.com" in url:
        refer = "https://movie.douban.com/"
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
            "Referer": refer,
            "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        rsp = requests.get(url, headers=headers, timeout=(5, 10))
        if rsp.status_code == 200:
            with open(pic, "wb") as file:
                file.write(rsp.content)
            return pic
        else:
            logging.error("requests.get err, status_code：%d" % rsp.status_code)
            return url
    except Exception as e:
        print(e)
        logging.error("download img err, url: %s" % url)
        return url


DATETIME_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")


def validate_datetime_strict(s: str) -> bool:
    if not isinstance(s, str) or not DATETIME_PATTERN.match(s):
        return False
    try:
        datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
        return True
    except ValueError:
        return False
