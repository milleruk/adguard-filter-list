# Private trial on your existing AdGuard Home

Filtering stays off for the whole house. It is switched on only for the devices you choose, so nobody else is affected.
Nothing is published, and `pause` returns the trial devices to normal at once.

Tested on AdGuard Home v1.0.3, v1.1.0-b.3, v0.107.80 and v0.107.65: only the chosen device was filtered, and afterwards
every setting matched the saved copy.

## You need

- The `millerdns-trial` folder on any computer at home with Python 3.8 or later. It can be the AdGuard Home machine.
- Your AdGuard Home address, user name and password
- One or two test devices with a **fixed IP address** (reserve it in your router)

If the computer has a firewall, let it accept a connection from AdGuard Home while `start` runs. AdGuard Home copies the
lists from it once, then no longer needs it.

## 1. Back up

Save a copy of `AdGuardHome.yaml`. The usual places are `/opt/AdGuardHome/`, or the `conf` folder you mounted for Docker.

```bash
sudo cp -p /opt/AdGuardHome/AdGuardHome.yaml ~/AdGuardHome.before-trial.yaml
```

The file holds your password hash, so keep it private.

## 2. Check

This changes nothing:

```bash
cd millerdns-trial
python3 millerdns_trial.py check --url http://192.168.1.2:3000 --user admin
```

- **READY:** carry on.
- **NOT READY, protection is off:** see [If protection is off](#if-protection-is-off).
- **NOT READY, filtering is on:** someone has switched it on since. Stop and find out why.

Then open the **Query log** and confirm it lists your devices' own addresses. If every query comes from one address, such as
your router or a Docker gateway, AdGuard Home cannot tell devices apart and this method will not work.

## 3. Start with one device

```bash
python3 millerdns_trial.py start --url http://192.168.1.2:3000 --user admin --client 192.168.1.50
```

The tool saves your settings, pauses your other block lists (they are inactive for everyone while filtering is off), adds
Standard and Shield, and switches filtering on for that device. If any step fails, it undoes the rest.

On the test device, turn off anything that bypasses your DNS: VPN, iCloud Private Relay, Android Private DNS, and the
browser's secure DNS. Then restart its Wi-Fi.

**Confirm that it works:** the query log should show the device's requests to `ad.doubleclick.net` as blocked, and the same
request from another device as allowed.

> The test device will also start using your custom rules and DNS rewrites. AdGuard Home ignores those while filtering is
> off, so check them if something odd happens.

## 4. Test

Use the device normally for two or three days, then work through `checklist.csv`. For any problem, record the blocked name
and rule from the query log.

| Order | Lists | Command option |
| --- | --- | --- |
| First | Standard and Shield | the default |
| Then | Add IoT, on a TV or speaker | `--lists standard shield iot` |
| Then | Pro or Ultimate | `--lists pro shield` or `--lists ultimate shield` |
| Last | Family and Bypass, on a child's device | `--lists standard shield family bypass` |

To change lists or devices, run `stop`, then `start` again.

## 5. Undo

| Situation | Do this |
| --- | --- |
| Something is broken now | `python3 millerdns_trial.py pause --url ... --user ...` |
| Carry on again | the same with `resume` |
| Trial finished | the same with `stop`. It removes the trial devices and lists, restores your other lists and compares every setting with the saved copy. |
| The tool is unavailable | In AdGuard Home: **Settings**, **Clients**, delete the clients named "MillerDNS trial". Filtering for them ends at once. |
| Last resort | Stop AdGuard Home, copy the backup file back, start it. Always stop it first, or it may overwrite the file. |

Devices remember blocked answers for a short time. If a site still fails after `pause`, restart the device's Wi-Fi.

## Doing it by hand

1. **Filters**, **Blocklists**: write down which lists are on, then switch them off.
2. In the trial folder run `python3 -m http.server 8099 --directory filters`. In AdGuard Home choose **Add blocklist**,
   **Add manually** and enter `http://COMPUTER-IP:8099/standard.txt`. Repeat for `shield.txt`, then stop the server.
3. **Settings**, **Clients**, **Add client**: enter a name and the device's IP address, switch off **Use global settings for
   Protection**, open **Protection** just below, switch on **Filter requests**, and save.
4. To undo: delete the client, remove the two lists and switch your old lists back on.

Before version 1.0 the names differ: **DNS blocklists**, **Add a custom list**, and **Client settings**.

## If protection is off

The main **Protection** switch overrides device settings, so filtering cannot be switched on for one device.

Switching protection on could affect everyone: blocked services, parental control and safe browsing become active if they
are configured. If filtering is on as well, everyone would be filtered. Do not improvise. Run a second AdGuard Home instead,
on a spare port or Raspberry Pi, and point only the test devices at it.
