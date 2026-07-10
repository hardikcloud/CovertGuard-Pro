"""Network covert channel using DNS queries and ICMP payloads."""

import struct
import os
import socket
import hashlib
import base64


class DNSCovertChannel:
    """Covert data exfiltration via DNS queries."""

    def __init__(self, dns_server: str = "8.8.8.8"):
        self.dns_server = dns_server
        self.domain = "covertguard.local"

    def _data_to_subdomains(self, data: bytes) -> list:
        hex_data = data.hex()
        chunks = [hex_data[i : i + 60] for i in range(0, len(hex_data), 60)]
        return chunks

    def _subdomains_to_data(self, subdomains: list) -> bytes:
        hex_data = "".join(subdomains)
        return bytes.fromhex(hex_data)

    def encode_as_dns_queries(self, data: bytes) -> list:
        header = struct.pack(">I", len(data))
        payload = header + data

        subdomains = self._data_to_subdomains(payload)
        queries = []
        for i, sub in enumerate(subdomains):
            query = f"{sub}.{i}.{self.domain}"
            queries.append(query)
        return queries

    def decode_from_dns_queries(self, queries: list) -> bytes:
        subdomains = []
        for query in queries:
            parts = query.split(".")
            if len(parts) >= 3:
                subdomains.append(parts[0])

        subdomains.sort(key=lambda x: int(x) if x.isdigit() else 0)

        payload = self._subdomains_to_data(subdomains)
        if len(payload) < 4:
            return b""
        data_length = struct.unpack(">I", payload[:4])[0]
        return payload[4 : 4 + data_length]


class ICMPCovertChannel:
    """Covert data exfiltration via ICMP echo requests."""

    def __init__(self, target: str = "127.0.0.1"):
        self.target = target

    def encode_as_icmp(self, data: bytes) -> list:
        header = struct.pack(">I", len(data))
        payload = header + data

        packets = []
        chunk_size = 64
        for i in range(0, len(payload), chunk_size):
            chunk = payload[i : i + chunk_size]
            icmp_type = 8
            icmp_code = 0
            icmp_checksum = 0
            icmp_id = os.getpid() & 0xFFFF
            icmp_seq = i // chunk_size

            header = struct.pack(">BBHHH", icmp_type, icmp_code, icmp_checksum, icmp_id, icmp_seq)
            icmp_checksum = self._calculate_checksum(header + chunk)
            header = struct.pack(">BBHHH", icmp_type, icmp_code, icmp_checksum, icmp_id, icmp_seq)

            packets.append(header + chunk)
        return packets

    def decode_from_icmp(self, packets: list) -> bytes:
        payload = b""
        for packet in packets:
            if len(packet) > 8:
                payload += packet[8:]

        data_length = struct.unpack(">I", payload[:4])[0]
        return payload[4 : 4 + data_length]

    def _calculate_checksum(self, data: bytes) -> int:
        if len(data) % 2:
            data += b"\x00"
        s = 0
        for i in range(0, len(data), 2):
            w = (data[i] << 8) + data[i + 1]
            s += w
        s = (s >> 16) + (s & 0xFFFF)
        s += s >> 16
        return ~s & 0xFFFF


class NetworkStego:
    """Unified network steganography interface."""

    def __init__(self, method: str = "dns", target: str = "8.8.8.8"):
        self.method = method
        if method == "dns":
            self.channel = DNSCovertChannel(target)
        elif method == "icmp":
            self.channel = ICMPCovertChannel(target)
        else:
            raise ValueError(f"Unsupported method: {method}")

    def encode(self, data: bytes) -> list:
        if self.method == "dns":
            return self.channel.encode_as_dns_queries(data)
        elif self.method == "icmp":
            return self.channel.encode_as_icmp(data)

    def decode(self, encoded: list) -> bytes:
        if self.method == "dns":
            return self.channel.decode_from_dns_queries(encoded)
        elif self.method == "icmp":
            return self.channel.decode_from_icmp(encoded)


def hide_in_dns(data: bytes, dns_server: str = "8.8.8.8") -> list:
    channel = DNSCovertChannel(dns_server)
    return channel.encode_as_dns_queries(data)


def extract_from_dns(queries: list) -> bytes:
    channel = DNSCovertChannel()
    return channel.decode_from_dns_queries(queries)


def hide_in_icmp(data: bytes, target: str = "127.0.0.1") -> list:
    channel = ICMPCovertChannel(target)
    return channel.encode_as_icmp(data)


def extract_from_icmp(packets: list) -> bytes:
    channel = ICMPCovertChannel()
    return channel.decode_from_icmp(packets)
