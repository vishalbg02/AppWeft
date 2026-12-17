from shipping import fee

failures = 0
for cart, expected in [(49, 5), (50, 0), (51, 0)]:
    cost = fee(cart)
    ok = cost == expected
    print(f"${cart} cart   ${cost} shipping   {'PASS' if ok else 'FAIL'}")
    failures += not ok
raise SystemExit(int(failures > 0))
