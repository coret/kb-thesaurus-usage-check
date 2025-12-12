#!/usr/bin/env python3
"""
Script to check thesaurus URI usage across datasets.
"""

import gzip
import io
import re
import requests
from SPARQLWrapper import SPARQLWrapper, JSON
from typing import Set, Optional, Dict, List, Tuple
from collections import defaultdict
import time


def query_sparql(endpoint: str, query: str, retries: int = 3) -> list:
    """
    Execute a SPARQL query and return results.

    Args:
        endpoint: SPARQL endpoint URL
        query: SPARQL query string
        retries: Number of retry attempts

    Returns:
        List of result bindings
    """
    sparql = SPARQLWrapper(endpoint)
    sparql.setQuery(query)
    sparql.setReturnFormat(JSON)

    for attempt in range(retries):
        try:
            results = sparql.query().convert()
            return results["results"]["bindings"]
        except Exception as e:
            if attempt < retries - 1:
                print(f"  Retry {attempt + 1}/{retries} after error: {e}")
                time.sleep(2)
            else:
                print(f"  Error querying {endpoint}: {e}")
                return []


def get_all_schemes() -> List[str]:
    """
    Get all scheme URIs from KB Production endpoint.

    Returns:
        List of scheme URIs
    """
    print("Fetching all schemes...")

    endpoint = "https://api.bibliotheken.nl/datasets/KB/Production/sparql"
    query = """
    SELECT DISTINCT ?scheme WHERE {
      ?s <http://www.w3.org/2004/02/skos/core#inScheme> ?scheme
    }
    """

    results = query_sparql(endpoint, query)
    schemes = [result["scheme"]["value"] for result in results]

    print(f"Found {len(schemes)} schemes")
    return schemes


def get_scheme_uris(scheme: str) -> Set[str]:
    """
    Get all URIs for a specific scheme from KB Production endpoint.

    Args:
        scheme: The scheme URI

    Returns:
        Set of URIs in this scheme
    """
    endpoint = "https://api.bibliotheken.nl/datasets/KB/Production/sparql"
    query = f"""
    SELECT ?uri WHERE {{
      ?uri <http://www.w3.org/2004/02/skos/core#inScheme> <{scheme}>
    }}
    """

    results = query_sparql(endpoint, query)
    uris = {result["uri"]["value"] for result in results}

    return uris


def get_all_scheme_uris() -> Tuple[Dict[str, Set[str]], Dict[str, str]]:
    """
    Get all schemes and their URIs from KB Production endpoint.

    Returns:
        Tuple of:
        - Dict mapping scheme URI to set of URIs in that scheme
        - Dict mapping URI to scheme URI (for reverse lookup)
    """
    schemes = get_all_schemes()

    if not schemes:
        print("Error: Could not fetch schemes")
        return {}, {}

    scheme_to_uris: Dict[str, Set[str]] = {}
    uri_to_scheme: Dict[str, str] = {}

    for scheme in schemes:
        scheme_name = scheme.split('/')[-1]
        print(f"  Fetching URIs for scheme: {scheme_name}")

        uris = get_scheme_uris(scheme)
        scheme_to_uris[scheme] = uris

        # Build reverse mapping
        for uri in uris:
            uri_to_scheme[uri] = scheme

        print(f"    Found {len(uris)} URIs")

    print(f"\nTotal URIs across all schemes: {len(uri_to_scheme)}")
    return scheme_to_uris, uri_to_scheme


def get_dataset_uris() -> list:
    """
    Get dataset URIs from NDE triplestore.

    Returns:
        List of dataset URIs
    """
    print("\nFetching dataset URIs...")

    endpoint = "https://triplestore.netwerkdigitaalerfgoed.nl/repositories/dataset-knowledge-graph"
    query = """
    PREFIX void: <http://rdfs.org/ns/void#>
    SELECT ?uri WHERE {
        ?s a void:Linkset;
        void:subjectsTarget ?uri ;
        void:objectsTarget ?terminologiebron .
        FILTER(CONTAINS(STR(?terminologiebron),"data.bibliotheken.nl"))
    }
    """

    results = query_sparql(endpoint, query)
    uris = [result["uri"]["value"] for result in results]

    print(f"Found {len(uris)} dataset URIs")
    return uris


def get_dataset_download_url(dataset_uri: str) -> Optional[str]:
    """
    Get the download URL for a dataset's n-triples distribution.

    Args:
        dataset_uri: URI of the dataset

    Returns:
        Download URL or None if not found
    """
    endpoint = "https://datasetregister.netwerkdigitaalerfgoed.nl/sparql"
    query = f"""
    PREFIX dcat: <http://www.w3.org/ns/dcat#>
    SELECT ?au WHERE {
      <{dataset_uri}> dcat:distribution ?o .
      ?o dcat:mediaType ?mt .
      FILTER(?mt = "application/n-triples" || ?mt = "application/json+ld" || ?mt = "text/turtle" || ?mt = "application/n-quads")
      ?o dcat:accessURL ?au;
    } LIMIT 1
    """

    results = query_sparql(endpoint, query)

    if results:
        return results[0]["au"]["value"]
    return None


def download_and_decompress(url: str) -> Optional[str]:
    """
    Download a file and decompress if gzipped.

    Args:
        url: URL to download

    Returns:
        File content as string or None on error
    """
    try:
        print(f"  Downloading: {url}")
        response = requests.get(url, timeout=60)
        response.raise_for_status()

        content = response.content

        # Check if gzipped
        if content[:2] == b'\x1f\x8b':
            print(f"  Decompressing gzipped file...")
            content = gzip.decompress(content)

        return content.decode('utf-8', errors='ignore')

    except Exception as e:
        print(f"  Error downloading {url}: {e}")
        return None


def count_scheme_refs(content: str, uri_to_scheme: Dict[str, str]) -> Dict[str, int]:
    """
    Count references to scheme URIs in the content.

    Args:
        content: File content to search
        uri_to_scheme: Dict mapping URI to scheme URI

    Returns:
        Dict mapping scheme URI to count of references
    """
    # Pattern to match URIs like <http://data.bibliotheken.nl/id/...>
    pattern = r'<(http://data\.bibliotheken\.nl/id/[^>]+)>'

    matches = re.findall(pattern, content)

    # Count occurrences per scheme
    scheme_counts: Dict[str, int] = defaultdict(int)

    for uri in matches:
        if uri in uri_to_scheme:
            scheme = uri_to_scheme[uri]
            scheme_counts[scheme] += 1

    return dict(scheme_counts)


def get_scheme_name(scheme_uri: str) -> str:
    """
    Extract a readable name from a scheme URI.

    Args:
        scheme_uri: Full scheme URI

    Returns:
        Short scheme name
    """
    return scheme_uri.split('/')[-1]


def main():
    """Main execution function."""
    print("=" * 80)
    print("Thesaurus Usage Checker")
    print("=" * 80)

    # Step 1: Get all schemes and their URIs
    scheme_to_uris, uri_to_scheme = get_all_scheme_uris()

    if not scheme_to_uris:
        print("Error: Could not fetch scheme URIs")
        return

    all_schemes = sorted(scheme_to_uris.keys())

    # Step 2: Get dataset URIs
    dataset_uris = get_dataset_uris()

    if not dataset_uris:
        print("Error: Could not fetch dataset URIs")
        return

    # Step 3: Process each dataset
    print("\n" + "=" * 80)
    print("Processing datasets...")
    print("=" * 80 + "\n")

    # Store results: dataset_uri -> {scheme_uri -> count}
    results: Dict[str, Dict[str, int]] = {}

    for i, dataset_uri in enumerate(dataset_uris, 1):
        print(f"[{i}/{len(dataset_uris)}] Processing: {dataset_uri}")

        # Get download URL
        download_url = get_dataset_download_url(dataset_uri)

        if not download_url:
            print(f"  No n-triples distribution found")
            results[dataset_uri] = {}
            continue

        # Download and process
        content = download_and_decompress(download_url)

        if not content:
            print(f"  Failed to download/decompress")
            results[dataset_uri] = {}
            continue

        # Count scheme references
        scheme_counts = count_scheme_refs(content, uri_to_scheme)
        results[dataset_uri] = scheme_counts

        # Print per-scheme counts for this dataset
        if scheme_counts:
            for scheme, count in sorted(scheme_counts.items(), key=lambda x: x[1], reverse=True):
                scheme_name = get_scheme_name(scheme)
                print(f"  {scheme_name}: {count}")
        else:
            print(f"  No scheme URI references found")

        print()

    # Print summary
    print("=" * 80)
    print("SUMMARY: COUNTS PER SCHEME PER DATASET")
    print("=" * 80)

    # Get all schemes that appear in results
    schemes_in_results = set()
    for counts in results.values():
        schemes_in_results.update(counts.keys())

    schemes_in_results = sorted(schemes_in_results)

    if not schemes_in_results:
        print("No scheme references found in any dataset.")
        return

    # Print header
    scheme_names = [get_scheme_name(s) for s in schemes_in_results]
    col_width = max(12, max(len(name) for name in scheme_names) + 2)
    header = f"{'Dataset URI':<50}"
    for name in scheme_names:
        header += f" {name:>{col_width}}"
    print(header)
    print("-" * len(header))

    # Print each dataset row
    for dataset_uri in dataset_uris:
        counts = results.get(dataset_uri, {})
        row = f"{dataset_uri:<50}"
        for scheme in schemes_in_results:
            count = counts.get(scheme, 0)
            row += f" {count:>{col_width}}"
        print(row)

    print("-" * len(header))

    # Print totals per scheme
    total_per_scheme: Dict[str, int] = defaultdict(int)
    for counts in results.values():
        for scheme, count in counts.items():
            total_per_scheme[scheme] += count

    print("\n" + "=" * 80)
    print("TOTAL OCCURRENCES PER SCHEME")
    print("=" * 80)
    print(f"{'Scheme':<50} {'Total Count':>15}")
    print("-" * 80)

    for scheme in sorted(schemes_in_results, key=lambda s: total_per_scheme[s], reverse=True):
        scheme_name = get_scheme_name(scheme)
        full_scheme = scheme
        count = total_per_scheme[scheme]
        print(f"{full_scheme:<50} {count:>15}")

    print("-" * 80)
    print(f"{'Total datasets processed:':<50} {len(dataset_uris):>15}")
    print(f"{'Total scheme references:':<50} {sum(total_per_scheme.values()):>15}")


if __name__ == "__main__":
    main()
