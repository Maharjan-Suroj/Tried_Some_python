import time

prompt = "python is actually pretty clean once you drop the boilerplate"
print(f"Type this:\n{prompt}\n")
input("Press Enter when ready...")

start = time.time()
typed = input("\n> ")
elapsed = time.time() - start

wpm = (len(typed.split()) / elapsed) * 60
accuracy = "exact match" if typed == prompt else "had typos"

print(f"\nTime: {elapsed:.2f}s | Speed: {wpm:.0f} WPM | {accuracy}")