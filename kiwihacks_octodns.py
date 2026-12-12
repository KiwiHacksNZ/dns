"""Local octoDNS tweaks for the KiwiHacks zones.

config.yaml points at the classes in this file, so every octoDNS command needs
the repo root on PYTHONPATH. The Makefile and the workflows set that up.
"""

from octodns_cloudflare import CloudflareProvider


class StableTtlCloudflareProvider(CloudflareProvider):
    """CloudflareProvider that reads mixed-TTL record sets the same way every time.

    Cloudflare stores a TTL on each value, but octoDNS has one TTL per record
    set. The stock provider takes the TTL (and Auto, proxied, comment and tags)
    from whichever value the API happens to list first. That order is not
    stable, so a set where someone added one value with a 1 hour TTL next to
    Auto values reads as Auto on one run and 3600 on the next. A dump then never
    round trips cleanly.

    This sorts the values first, so a set reads as Auto if any value is Auto
    (Cloudflare sends Auto as ttl=1), otherwise as its lowest TTL. Mixed sets
    are left alone in Cloudflare. If config/ later changes such a set, the apply
    rewrites all its values with the one TTL from config/.
    """

    def _record_for(self, zone, name, _type, records, lenient):
        records = sorted(
            records,
            key=lambda r: (r.get('ttl', 0), str(r.get('content', ''))),
        )
        return super()._record_for(zone, name, _type, records, lenient)
