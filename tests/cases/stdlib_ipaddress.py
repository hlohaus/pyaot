import ipaddress

a = ipaddress.ip_address("192.168.1.10")
print(a, type(a).__name__, a.version, int(a))
print(a.packed, a.exploded, a.compressed)
print(a.reverse_pointer)
print(a.is_private, a.is_global, a.is_loopback)
print(ipaddress.ip_address("8.8.8.8").is_global)
print(ipaddress.ip_address("100.64.0.1").is_private,
      ipaddress.ip_address("100.64.0.1").is_global)
print(ipaddress.ip_address("127.0.0.1").is_loopback)
print(ipaddress.ip_address("169.254.1.1").is_link_local)
print(ipaddress.ip_address("224.0.0.1").is_multicast)
print(ipaddress.ip_address("0.0.0.0").is_unspecified)
print(ipaddress.ip_address("240.0.0.1").is_reserved)
print(ipaddress.IPv4Address(0x0A000001))
print(ipaddress.IPv4Address(b"\x0a\x00\x00\x01"))
print(a + 5, a - 5, int(a) - int(ipaddress.ip_address("192.168.1.1")))
print(a > ipaddress.ip_address("192.168.1.1"))
print(sorted([ipaddress.ip_address("10.0.0.2"),
              ipaddress.ip_address("10.0.0.1")]))
for bad in ("01.2.3.4", "1.2.3", "1.2.3.256", "1.2.3.x"):
    try:
        ipaddress.ip_address(bad)
    except ValueError as e:
        print("ValueError", e)

b = ipaddress.ip_address("2001:db8::1")
print(b, type(b).__name__, b.version)
print(b.exploded, b.compressed)
print(b.reverse_pointer)
print(b.is_private, b.is_global)
print(ipaddress.ip_address("::1").is_loopback)
print(ipaddress.ip_address("::").is_unspecified)
print(ipaddress.ip_address("fe80::1").is_link_local)
print(ipaddress.ip_address("ff02::1").is_multicast)
print(ipaddress.ip_address("::ffff:192.168.0.1").ipv4_mapped)
print(ipaddress.ip_address("::ffff:8.8.8.8").is_global)
print(ipaddress.ip_address("2002:0a00:0001::").sixtofour)
print(ipaddress.IPv6Address("2001:0:4136:e378:8000:63bf:3fff:fdd2").teredo)
print(ipaddress.ip_address("fe80::1%eth0"),
      ipaddress.ip_address("fe80::1%eth0").scope_id)
print(ipaddress.IPv6Address("2001:0:0:1:0:0:0:1").compressed)
for bad in ("1::2::3", "12345::", "1:2:3:4:5:6:7", "gggg::"):
    try:
        ipaddress.ip_address(bad)
    except ValueError:
        print("ValueError", bad)

net = ipaddress.ip_network("192.168.1.0/24")
print(net, net.network_address, net.broadcast_address)
print(net.netmask, net.hostmask, net.prefixlen)
print(net.num_addresses, net.with_prefixlen)
print(net.with_netmask, net.with_hostmask)
print(a in net, ipaddress.ip_address("10.0.0.1") in net)
print(list(ipaddress.ip_network("10.0.0.0/30").hosts()))
print(list(ipaddress.ip_network("10.0.0.0/31").hosts()))
print(list(ipaddress.ip_network("10.0.0.1/32").hosts()))
print([str(h) for h in ipaddress.ip_network("2001:db8::/126").hosts()])
print(net[0], net[1], net[-1])
try:
    print(net[256])
except IndexError as e:
    print("IndexError", e)
try:
    ipaddress.ip_network("192.168.1.10/24")
except ValueError as e:
    print("ValueError", e)
print(ipaddress.ip_network("192.168.1.10/24", strict=False))
print(ipaddress.IPv4Network("10.0.0.0/255.0.0.0"))
print(ipaddress.IPv4Network("10.0.0.0/0.255.255.255"))
print(ipaddress.IPv4Network((0x0A000000, 8)))
print(list(ipaddress.ip_network("10.0.0.0/30").subnets()))
print(ipaddress.ip_network("10.0.0.0/30").supernet())
print(net.overlaps(ipaddress.ip_network("192.168.1.128/25")))
print(ipaddress.ip_network("192.168.1.0/25").subnet_of(net))
print(net.supernet_of(ipaddress.ip_network("192.168.1.0/25")))
print(list(ipaddress.ip_network("10.0.0.0/29").address_exclude(
    ipaddress.ip_network("10.0.0.0/30"))))
print(net.is_private, ipaddress.ip_network("8.8.8.0/24").is_global)

iface = ipaddress.ip_interface("192.168.1.10/24")
print(iface, type(iface).__name__, iface.ip, iface.network)
print(iface.netmask, iface.hostmask, iface.with_prefixlen)
print(iface.with_netmask, iface.with_hostmask)
iface6 = ipaddress.ip_interface("2001:db8::1/64")
print(iface6, iface6.network, iface6.ip)

print(list(ipaddress.collapse_addresses([
    ipaddress.ip_network("10.0.0.128/25"),
    ipaddress.ip_network("10.0.0.0/25"),
    ipaddress.ip_network("10.0.1.0/24"),
])))
print(list(ipaddress.summarize_address_range(
    ipaddress.ip_address("10.0.0.0"),
    ipaddress.ip_address("10.0.0.255"))))
print(list(ipaddress.summarize_address_range(
    ipaddress.ip_address("10.0.0.1"),
    ipaddress.ip_address("10.0.0.6"))))
print(ipaddress.v4_int_to_packed(0x01020304))
print(ipaddress.v6_int_to_packed(1))
print(ipaddress.get_mixed_type_key(a))
print(hash(a) == hash(ipaddress.ip_address("192.168.1.10")))
print(repr(a), repr(net), repr(iface))
