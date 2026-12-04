"""
CSCC 32.1 - Final Project
Problem  : Critical Section Problem
Solutions: 1) Mutex (threading.Lock)
           2) Semaphore (threading.Semaphore)

Scenario : Several threads share one bank balance. Each thread makes
           deposits of 1 peso. The critical section is the part of the
           code that reads and updates the shared balance.
"""

import threading
import time

NUM_THREADS = 5        # how many threads run at the same time
DEPOSITS_EACH = 1000   # deposits made by each thread
EXPECTED = NUM_THREADS * DEPOSITS_EACH

balance = 0            # the shared resource


def reset():
    global balance
    balance = 0


def run_threads(worker):
    """Start all threads, wait for them to finish, return the final balance."""
    reset()
    threads = []
    for i in range(NUM_THREADS):
        t = threading.Thread(target=worker, args=(i + 1,))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    return balance


# ---------------------------------------------------------------
# 0) NO SYNCHRONIZATION  (shows the problem: a race condition)
# ---------------------------------------------------------------
def deposit_unsafe(thread_id):
    global balance
    for _ in range(DEPOSITS_EACH):
        # ---- critical section (unprotected) ----
        temp = balance          # read
        time.sleep(0)           # let another thread run (makes the race visible)
        balance = temp + 1      # write
        # ----------------------------------------


# ---------------------------------------------------------------
# 1) SOLUTION 1: MUTEX  (threading.Lock)
#    Only the thread that holds the lock can enter the critical section.
# ---------------------------------------------------------------
mutex = threading.Lock()


def deposit_with_mutex(thread_id):
    global balance
    for _ in range(DEPOSITS_EACH):
        mutex.acquire()         # entry section: lock
        # ---- critical section ----
        temp = balance
        time.sleep(0)
        balance = temp + 1
        # --------------------------
        mutex.release()         # exit section: unlock


# ---------------------------------------------------------------
# 2) SOLUTION 2: SEMAPHORE  (threading.Semaphore)
#    A semaphore starting at 1 (binary semaphore) allows only one
#    thread inside the critical section at a time.
#    wait()   -> acquire()   (P operation)
#    signal() -> release()   (V operation)
# ---------------------------------------------------------------
semaphore = threading.Semaphore(1)


def deposit_with_semaphore(thread_id):
    global balance
    for _ in range(DEPOSITS_EACH):
        semaphore.acquire()     # wait (P)
        # ---- critical section ----
        temp = balance
        time.sleep(0)
        balance = temp + 1
        # --------------------------
        semaphore.release()     # signal (V)


# ---------------------------------------------------------------
# DEMONSTRATION
# ---------------------------------------------------------------
def show(title, result):
    status = "CORRECT" if result == EXPECTED else "WRONG (race condition!)"
    print(f"{title:<28} Final balance: {result:>5}  Expected: {EXPECTED}  -> {status}")


if __name__ == "__main__":
    print("=" * 75)
    print("CRITICAL SECTION PROBLEM - Mutex and Semaphore")
    print(f"{NUM_THREADS} threads x {DEPOSITS_EACH} deposits each")
    print("=" * 75)

    show("No synchronization:", run_threads(deposit_unsafe))
    show("Solution 1 - Mutex:", run_threads(deposit_with_mutex))
    show("Solution 2 - Semaphore:", run_threads(deposit_with_semaphore))

    print("=" * 75)
    print("Without protection, threads overwrite each other's updates.")
    print("Mutex and Semaphore make sure only ONE thread is in the critical")
    print("section at a time, so the final balance is always correct.")
