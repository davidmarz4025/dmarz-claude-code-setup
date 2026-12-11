# Inventory reconciliation (reference)

Two systems of record can show the same item in different locations; a location
difference is expected and is not a discrepancy. A real discrepancy is a quantity
mismatch on the same item + line. Reconciliation normalizes part numbers
(dash/space-insensitive) before matching and reports only true mismatches.
