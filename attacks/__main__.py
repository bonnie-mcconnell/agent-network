"""Run all three attacks: python -m attacks"""
from attacks import bad_work, fake_reviews, impersonation

for title, attack in (("IMPERSONATION", impersonation), ("FAKE REVIEWS", fake_reviews),
                      ("BAD WORK", bad_work)):
    print(f"\n=== {title} ===")
    attack.main()
