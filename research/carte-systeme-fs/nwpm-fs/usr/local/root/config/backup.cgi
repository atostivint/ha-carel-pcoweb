#!/bin/sh
cat << EOF
Content-type: Application/zip
name: diskflash.img
EOF
cat /usr/http/admin/flashdisk.img
