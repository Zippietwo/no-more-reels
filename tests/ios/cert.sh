#!/bin/sh
# Makes a throwaway certificate for the made-up Instagram: cert.sh FOLDER
set -e
mkdir -p "$1"; cd "$1"
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -keyout ca.key -out ca.pem -subj "/CN=no-more-reels test" 2>/dev/null
openssl req -newkey rsa:2048 -nodes -keyout key.pem -out req.pem -subj "/CN=www.instagram.com" 2>/dev/null
printf 'subjectAltName=DNS:www.instagram.com,DNS:l.instagram.com,DNS:x.cdninstagram.com\nextendedKeyUsage=serverAuth\nbasicConstraints=CA:FALSE\n' > ext
openssl x509 -req -in req.pem -CA ca.pem -CAkey ca.key -CAcreateserial -days 30 -extfile ext -out cert.pem 2>/dev/null
rm -f ca.key req.pem ext
