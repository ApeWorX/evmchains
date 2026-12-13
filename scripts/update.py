"""Script updates chains.py constants file with up to date data.

To add new chains to this module, update CHAIN_IDS below and re-run the script. See
README.md for more details.
"""

import logging
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from pprint import PrettyPrinter
from typing import Any
from urllib.parse import urljoin

import requests

from evmchains.types import Chain

INCLUDE_PROTOCOLS = ["http", "https"]
SOURCE_URL = (
    "https://raw.githubusercontent.com/ethereum-lists/chains/master/_data/chains/"
)
CHAIN_CONST_FILE = Path(__file__).parent.parent / "evmchains" / "chains.py"
BLACKLIST_STRINGS = [
    # 2024-01-19: Node appears to be broken.  Returning errors on simple requests.
    "rpc.blocknative.com",
    # 2024-09-05: Node returning 504s for days.
    "rpc-sepolia.rockx.com",
]

# Manual chain metadata for chains that are missing from (or wrong in) the
# ethereum-lists repo. Keyed by chain ID. When a chain ID listed in CHAIN_IDS
# also appears here, this data is used instead of fetching from the source repo.
# Use this for chains that aren't registered upstream, or for reused-chain-ID
# collisions where upstream resolves the ID to a different chain.
OVERRIDES: dict[int, dict[str, Any]] = {
    # Hyperliquid HyperEVM mainnet. Chain ID 999 is a known reused-chain-ID
    # collision; ethereum-lists/chains assigns 999 to Wanchain Testnet.
    999: {
        "name": "Hyperliquid",
        "chain": "HYPE",
        "rpc": ["https://rpc.hyperliquid.xyz/evm"],
        "faucets": [],
        "nativeCurrency": {"name": "Hype", "symbol": "HYPE", "decimals": 18},
        "infoURL": "https://hyperfoundation.org/",
        "shortName": "hyperliquid",
        "chainId": 999,
        "networkId": 999,
        "explorers": [
            {
                "name": "hyperevmscan",
                "url": "https://hyperevmscan.io",
                "standard": "EIP3091",
            }
        ],
        "features": [{"name": "EIP155"}, {"name": "EIP1559"}],
    },
    # Ronin Saigon testnet. Chain ID 2021 is a known reused-chain-ID collision;
    # ethereum-lists/chains assigns 2021 to Edgeware EdgeEVM.
    2021: {
        "name": "Saigon Testnet",
        "chain": "Ronin",
        "rpc": ["https://saigon-testnet.roninchain.com/rpc"],
        "faucets": ["https://faucet.roninchain.com"],
        "nativeCurrency": {"name": "RON", "symbol": "RON", "decimals": 18},
        "infoURL": "https://roninchain.com",
        "shortName": "saigon",
        "chainId": 2021,
        "networkId": 2021,
        "explorers": [
            {
                "name": "Ronin Saigon Block Explorer",
                "url": "https://saigon-app.roninchain.com",
                "standard": "EIP3091",
            }
        ],
    },
}

# Mapping of Ape ecosystem:network to chain IDs. These are the chains that we will be
# fetching.
CHAIN_IDS = {
    "abstract": {
        "mainnet": 2741,
        "testnet": 11124,
    },
    "apechain": {
        "mainnet": 33139,
        "curtis": 33111,
    },
    "arbitrum": {
        "mainnet": 42161,
        "nova": 42170,
        "sepolia": 421614,
    },
    "arc": {
        "mainnet": 5042,
        "testnet": 5042002,
    },
    "astar": {
        "mainnet": 592,
    },
    "avalanche": {
        "mainnet": 43114,
        "fuji": 43113,
    },
    "base": {
        "mainnet": 8453,
        "sepolia": 84532,
    },
    "berachain": {
        "mainnet": 80094,
        "bepolia": 80069,
    },
    "blast": {
        "mainnet": 81457,
        "sepolia": 168587773,
    },
    "bsc": {
        "mainnet": 56,
        "opbnb": 204,
        "opbnb-testnet": 5611,
        "testnet": 97,
    },
    "bttc": {
        "mainnet": 199,
        "donau": 1029,
    },
    "celo": {
        "mainnet": 42220,
        "sepolia": 11142220,
    },
    "cronos": {
        "mainnet": 25,
        "testnet": 338,
    },
    "cronos-zkevm": {
        "mainnet": 388,
        "testnet": 240,
    },
    "crossfi": {
        "mainnet": 4158,
        "testnet": 4157,
    },
    "ethereum": {
        "mainnet": 1,
        "hoodi": 560048,
        "sepolia": 11155111,
    },
    "fantom": {
        "mainnet": 250,
    },
    "filecoin": {
        "mainnet": 314,
        "calibration": 314159,
    },
    "flow-evm": {
        "mainnet": 747,
        "testnet": 545,
    },
    "fraxtal": {
        "mainnet": 252,
        "hoodi": 2523,
    },
    "geist": {
        "mainnet": 63157,
        "polter": 631571,
    },
    "hemi": {
        "mainnet": 43111,
        "testnet": 743111,
    },
    "gnosis": {
        "mainnet": 100,
        "chiado": 10200,
    },
    "hyperliquid": {
        "mainnet": 999,
        "testnet": 998,
    },
    "ink": {
        "mainnet": 57073,
        "sepolia": 763373,
    },
    "katana": {
        "mainnet": 747474,
        "bokuto": 737373,
    },
    "lens": {
        "mainnet": 232,
        "sepolia": 37111,
    },
    "linea": {
        "mainnet": 59144,
        "sepolia": 59141,
    },
    "lumia": {
        "beam": 2030232745,
        "prism": 994873017,
        "testnet": 1952959480,
    },
    "mantle": {
        "mainnet": 5000,
        "hoodi": 50002,
        "sepolia": 5003,
        "testnet": 5001,
    },
    "megaeth": {
        "mainnet": 4326,
        "testnet": 6343,
    },
    "metis": {
        "mainnet": 1088,
    },
    "monad": {
        "mainnet": 143,
        "testnet": 10143,
    },
    "moonbeam": {
        "mainnet": 1284,
        "moonbase": 1287,
        "moonriver": 1285,
    },
    "oort": {
        "mainnet": 970,
        "dev": 9700,
    },
    "optimism": {
        "mainnet": 10,
        "sepolia": 11155420,
    },
    "palm": {
        "mainnet": 11297108109,
        "testnet": 11297108099,
    },
    "plasma": {
        "mainnet": 9745,
        "testnet": 9746,
    },
    "polygon": {
        "mainnet": 137,
        "amoy": 80002,
    },
    "polynomial": {
        "mainnet": 8008,
        "sepolia": 80008,
    },
    "robinhood": {
        "mainnet": 4663,
        "testnet": 46630,
    },
    "ronin": {
        "mainnet": 2020,
        "testnet": 2021,
    },
    "rootstock": {
        "mainnet": 30,
        "testnet": 31,
    },
    "scroll": {
        "mainnet": 534352,
        "sepolia": 534351,
    },
    "sei": {
        "mainnet": 1329,
        "testnet": 1328,
    },
    "shape": {
        "mainnet": 360,
        "sepolia": 11011,
    },
    "shibarium": {
        "mainnet": 109,
        "puppynet": 157,
    },
    "soneium": {
        "mainnet": 1868,
        "minato": 1946,
    },
    "sonic": {
        "mainnet": 146,
        "testnet": 14601,
    },
    "sophon": {
        "mainnet": 50104,
        "sepolia": 531050104,
    },
    "swellchain": {
        "mainnet": 1923,
        "sepolia": 1924,
    },
    "taiko": {
        "mainnet": 167000,
        "hoodi": 167013,
    },
    "tempo": {
        "mainnet": 4217,
        "moderato": 42431,
    },
    "unichain": {
        "mainnet": 130,
        "sepolia": 1301,
    },
    "wemix": {
        "mainnet": 1111,
        "testnet": 1112,
    },
    "world-chain": {
        "mainnet": 480,
        "sepolia": 4801,
    },
    "xai": {
        "mainnet": 660279,
        "sepolia": 37714555429,
    },
    "xmtp": {
        "mainnet": 24132016,
        "sepolia": 241320161,
    },
    "zetachain": {
        "mainnet": 7000,
        "testnet": 7001,
    },
    "zksync": {
        "mainnet": 324,
        "sepolia": 300,
    },
    "zora": {
        "mainnet": 7777777,
        "sepolia": 999999999,
    },
}

pp = PrettyPrinter(indent=4)
logger = logging.getLogger("update")
logger.setLevel(logging.DEBUG)


def stamp() -> str:
    """UTC timestamp for file header."""
    return str(datetime.now(tz=timezone.utc))


def ensure_dict(d: dict[str, Any], key: str):
    """Ensures a dict value at key."""
    if key in d and isinstance(d[key], dict):
        return
    d[key] = {}


def is_uri_blacklisted(uri: str) -> bool:
    """Check if a URI is blacklisted."""
    for blacklisted in BLACKLIST_STRINGS:
        if blacklisted in uri:
            return True
    return False


def fetch_chain(chain_id: int) -> Chain:
    """Fetch a chain from the ethereum-lists repo (or a local override)."""
    if chain_id in OVERRIDES:
        logger.info(f"Using local override for chain {chain_id}")
        chain = Chain.model_validate(OVERRIDES[chain_id])
    else:
        url = urljoin(SOURCE_URL, f"eip155-{chain_id}.json")

        logger.info(f"GET {url}")
        response = requests.get(url)
        response.raise_for_status()

        chain = Chain.model_validate_json(response.text)

    # Filter out blacklisted URIs
    chain.rpc = list(filter(lambda rpc: not is_uri_blacklisted(rpc), chain.rpc))

    # Filter out unwanted protocols (e.g. websocket)
    chain.rpc = list(
        filter(lambda rpc: rpc.split(":")[0] in INCLUDE_PROTOCOLS, chain.rpc)
    )

    return chain


def fetch_chains() -> dict[str, dict[str, Chain]]:
    """Fetch all chains from the ethereum-lists repo."""
    chains: dict[str, dict[str, Chain]] = {}
    for ecosystem, networks in CHAIN_IDS.items():
        for network, chain_id in networks.items():
            logger.info(f"Fetching chain {ecosystem}:{network} ({chain_id})")
            ensure_dict(chains, ecosystem)
            chains[ecosystem][network] = fetch_chain(chain_id)
    return chains


def write_chain_const(chains: dict[str, dict[str, Chain]]):
    """Write the file with Python constant."""
    stamp_str = stamp()
    file_str = '"""Constants containing metadata for EVM-comaptitble chains.\n\n'
    file_str += "!!!!!!!!!!!!!!!!!!!!!!!!! WARNING !!!!!!!!!!!!!!!!!!!!!!!!!\n"
    file_str += "!!!! DO NOT EDIT THIS FILE DIRECTLY!                   !!!!\n"
    file_str += "!!!! This file is auto-generated by scripts/update.py  !!!!\n"
    file_str += f"!!!! {stamp_str}{' ' * (50 - len(stamp_str))}!!!!\n"
    file_str += "!!!!!!!!!!!!!!!!!!!!!!!!! WARNING !!!!!!!!!!!!!!!!!!!!!!!!!\n"
    file_str += '"""\n\n'
    file_str += "PUBLIC_CHAIN_META: dict[str, dict[str, dict]] = {\n"

    for ecosystem, networks in chains.items():
        file_str += f'    "{ecosystem}": {{\n'
        for network, chain in networks.items():
            # pprint to make a somewhat pythonic string output
            file_str += f'        "{network}": {pp.pformat(chain.model_dump())},\n'
        file_str += "    },\n"
    file_str += "}\n"

    with CHAIN_CONST_FILE.open("w") as const_file:
        const_file.write(file_str)

    # Format result w/ ruff. This must run after the file is closed so the
    # buffered contents are flushed to disk first; otherwise ruff sees an
    # incomplete file and the unformatted contents get written on close.
    # Run ruff through uv so it works even when ruff is not on PATH.
    if (
        result := subprocess.run(
            ["uv", "run", "ruff", "format", str(CHAIN_CONST_FILE)],
            capture_output=True,
            check=False,
        )
    ).returncode != 0:
        raise RuntimeError(result.stderr)


def main():
    """Fetch data and update the constants file."""
    logger.info("Fetching chain data...")
    logger.info(f"    Source: {SOURCE_URL}")
    logger.info(f"    Dest: {CHAIN_CONST_FILE}")
    chains = fetch_chains()
    write_chain_const(chains)


if __name__ == "__main__":
    main()
