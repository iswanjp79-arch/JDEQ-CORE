from feature_store import OfflineStore

def main():
    offline = OfflineStore()
    offline.add("u1", 10, 10, "purchases@1", 1.0)
    offline.add("u1", 20, 25, "purchases@1", 2.0)

    print("=== PIT Join Demo (TTL=15) ===")
    print(f"Label 15 (Valid Row A)       : {offline.get_pit_join('u1', 15, 'purchases@1', 15)}")
    print(f"Label 22 (Backfill Blocked)  : {offline.get_pit_join('u1', 22, 'purchases@1', 15)}")
    print(f"Label 26 (Backfill Applied)  : {offline.get_pit_join('u1', 26, 'purchases@1', 15)}")
    print(f"Label 36 (Both TTL Expired)  : {offline.get_pit_join('u1', 36, 'purchases@1', 15)}")

if __name__ == "__main__":
    main()