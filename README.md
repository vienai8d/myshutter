# myshutter

## Installation

```
sudo pip3 install paho-mqtt
mkdir -p ~/git-clone
cd ~/git-clone
git clone https://github.com/vienai8d/myshutter.git
```

## /etc/rc.local
Add the following to `/etc/rc.local`.
```
MYSHUTTER_DIR=/home/pi/git-clone/myshutter
MYSHUTTER_BEEBOTTE_TOKEN=<MY_IFTTT_TOKEN>
MYSHUTTER_SLACK_WEBHOOK=<MY_WEBHOOK_URL>
sudo /usr/bin/python3 ${MYSHUTTER_DIR}/main.py ${MYSHUTTER_BEEBOTTE_TOKEN} \
  --cacert ${MYSHUTTER_DIR}/mqtt.beebotte.com.pem \
  --slack ${MYSHUTTER_SLACK_WEBHOOK}
```

## Google Home voice control (Matter)

Google Home (Matter hub) → Matterbridge on the Synology NAS (matterbridge-webhooks) → HTTP → `shutter/api.py` on the Pi → GPIO.

### Pi: HTTP API
```
echo "MYSHUTTER_API_TOKEN=$(python3 -c 'import secrets;print(secrets.token_hex(16))')" > ~/.myshutter-api.env
chmod 600 ~/.myshutter-api.env
sudo cp shutter/myshutter-api.service /etc/systemd/system/
sudo systemctl enable --now myshutter-api
```
`GET http://<pi>:8080/<token>/up|down|stop`. Fixed IP: append to `/etc/dhcpcd.conf`
```
interface wlan0
static ip_address=192.168.11.19/24
static routers=192.168.11.1
static domain_name_servers=192.168.11.1
```
Pi Zero W Wi-Fi keeps dropping with power save on; `/etc/dhcpcd.exit-hook`:
```
if [ "$interface" = wlan0 ]; then /sbin/iw dev wlan0 set power_save off; fi
```

### NAS: Matterbridge
0. Enable IPv6 (Auto) on the NAS LAN interface — Matter needs it; IPv4 stays as is.
1. Create folders `/volume1/docker/matterbridge/Matterbridge` and `/volume1/docker/matterbridge/.matterbridge`.
2. Container Manager > Project > Create, path `/volume1/docker/matterbridge`, use `nas/docker-compose.yml`.
3. Open `http://<nas>:8283`, install plugin `matterbridge-webhooks` and configure (the "Test" button really moves the shutter):
   - Outlets > `シャッター` (on = close, off = open; shows the last Google Home command, not the real position)
     - On URL: `http://192.168.11.19:8080/<token>/down`
     - Off URL: `http://192.168.11.19:8080/<token>/up`
   - Webhooks > `シャッター止める` (deviceType Outlet; turns itself off right after being turned on): `http://192.168.11.19:8080/<token>/stop`

   Turning everything off in Google Home may include this outlet and open the shutter.
4. Restart Matterbridge, then in the Google Home app: Add device > Matter > scan the QR code shown in the Matterbridge UI.
5. Google Home app > Automations: 「シャッターを閉めて」 → turn `シャッター` on, 「シャッターを開けて」 → turn it off, 「シャッターを止めて」 → turn `シャッター止める` on.
   For a one-tap stop button, add a phone home screen shortcut to the stop automation.
