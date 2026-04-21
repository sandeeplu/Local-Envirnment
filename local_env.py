#!/usr/bin/env python3

"""
ChemEnv coordination environment analysis

Usage:
    python chemenv.py structure.cif
"""

import sys
import warnings

warnings.filterwarnings(
    "ignore",
    message=".*fractional coordinates rounded to ideal values.*"
)

from pymatgen.io.cif import CifParser
from pymatgen.analysis.chemenv.coordination_environments.coordination_geometry_finder import (
    LocalGeometryFinder,
)
from pymatgen.analysis.chemenv.coordination_environments.chemenv_strategies import (
    SimplestChemenvStrategy,
)
from pymatgen.analysis.chemenv.coordination_environments.structure_environments import (
    LightStructureEnvironments,
)


def load_structure(filename):
    """Load structure from CIF file (no deprecation warning)."""
    parser = CifParser(filename)
    structure = parser.parse_structures(primitive=True)[0]
    return structure


def analyze_structure(structure):
    """Run ChemEnv analysis and print results."""
    print(f"\nStructure loaded with {len(structure)} sites\n")

    # Initialize geometry finder
    lgf = LocalGeometryFinder()
    lgf.setup_structure(structure)

    print("Computing structure environments...\n")

    # Compute environments
    structure_environments = lgf.compute_structure_environments(
        maximum_distance_factor=1.41,
        only_cations=False,
    )

    # Apply strategy
    strategy = SimplestChemenvStrategy()
    lse = LightStructureEnvironments.from_structure_environments(
        strategy=strategy,
        structure_environments=structure_environments,
    )

    print("=== Coordination Environments ===\n")

    for i, site in enumerate(structure):
        #coords = [round(x, 4) for x in site.frac_coords]
        coords = [f"{float(x):.4f}" for x in site.frac_coords]
        print(f"Site {i}: {site.species_string}")
        print(f"  Fractional coords: {coords}")

        ce_list = lse.coordination_environments[i]

        if ce_list is None:
            print("  Environment: None detected\n")
            continue

        for ce in ce_list:
            print(f"  → {ce['ce_symbol']} (fraction = {ce['ce_fraction']:.3f})")

        print()


def main():
    if len(sys.argv) != 2:
        print("Usage: python chemenv.py structure.cif")
        sys.exit(1)

    filename = sys.argv[1]
    structure = load_structure(filename)
    analyze_structure(structure)


if __name__ == "__main__":
    main()
