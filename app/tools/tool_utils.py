def simulate_failure():
    import random, time

    r = random.random()

    if r < 0.1:   # reduced from 0.2
        raise Exception("Timeout")

    if r < 0.15:  # reduced from 0.3
        return {"malformed": True}

    time.sleep(0.1)