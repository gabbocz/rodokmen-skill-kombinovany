"""Testy nesmí psát do skutečné paměti far a knih v domovské složce; komu o ni jde, nastaví si vlastní."""
import os

os.environ["RODOKMEN_PAMET"] = "ne"
