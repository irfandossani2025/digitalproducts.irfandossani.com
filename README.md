# Swipewire Designs storefront

Production: https://digitalproducts.irfandossani.com/  
Source of truth for pricing, variants, checkout, and purchase delivery: https://payhip.com/SwipewireDesigns

## Working on the site

`main` contains the public catalogue snapshot, generator, article source and generated site. The snapshot was verified against all four public Payhip pages on 12 December 2026. Product assets are optimized copies of public Payhip preview artwork, not paid files. Product pages use exact Payhip product URLs; no local payments or buyer accounts. Where only one official image exists, the second panel is a clearly labelled product-details preview.

Run `python3 build.py && python3 validate.py` from this directory. Updating copy or articles does not need Node, Laravel, a DB, or an on-server build. `media.py` refreshes publicly approved preview artwork with Python and ImageMagick. `php -S 127.0.0.1:8753 -t site` previews the site. Add or retire products in the catalogue after verifying their public availability and prices; review snapshots before publishing. Editions beyond this initial 60-product import should update the count baseline.

## Deploy

Plesk deploys the **production** branch into the exact subdomain document root. That branch contains only the contents of `site/`. Pull and deploy there after testing. Do not deploy the main branch directly to the document root. Static pages are intentionally buildless on Plesk. Revert by deploying a prior verified production commit; never touch the parent site's document root.

## Contact

The contact page opens a pre-filled message to `support@irfandossani.com` in the visitor’s mail app by default. No SMTP password is stored. Optional on-site delivery can be activated after the Plesk local outbound transport is verified: configure an owner-only PHP file named `swipewire-mail.php` one level above the site document root, returning `['enabled'=>true,'rate_file'=>'/absolute/private/writable/swipewire-rates.json']`; the file and rate directory must not be web-accessible. Verify a mailbox receipt before treating that transport as live. The website does not store customer information in the repository. Payhip continues handling payments and receipt information.

Hosted editable WhatsApp greetings are a separate future phase, not represented as live products here.
