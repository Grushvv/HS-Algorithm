from dataclasses import dataclass
from typing import List
import random


@dataclass
class Message:
    origin_uid: int
    direction: int      # -1 = left, +1 = right
    hops_left: int
    outgoing: bool      # True = outbound, False = inbound


def generate_unique_uids(n: int, low: int = 1, high: int = 1000) -> List[int]:
    if high - low + 1 < n:
        raise ValueError("Range is too small to generate unique UIDs.")
    return random.sample(range(low, high + 1), n)


def hs_leader_election(uids: List[int]):
    """
    Симуляція HS-алгоритму в синхронному двонапрямленому кільці.

    Повертає:
        winner_uid      - UID переможця
        rounds          - кількість синхронних раундів
        total_messages  - загальна кількість переданих повідомлень
        total_phases    - кількість фаз, які пройшов лідер
    """

    n = len(uids)

    if n == 0:
        raise ValueError("Ring must contain at least one process.")
    if len(set(uids)) != n:
        raise ValueError("All UIDs must be unique.")

    if n == 1:
        return uids[0], 0, 0, 1

    active = [True] * n
    phase = [0] * n
    waiting_left = [False] * n
    waiting_right = [False] * n

    incoming = [[] for _ in range(n)]
    next_incoming = [[] for _ in range(n)]

    total_messages = 0
    rounds = 0
    winner_uid = None
    winner_phase = None

    def send_initial_phase_messages(i: int):
        nonlocal total_messages

        dist = 2 ** phase[i]

        waiting_left[i] = True
        waiting_right[i] = True

        left_neighbor = (i - 1) % n
        next_incoming[left_neighbor].append(
            Message(
                origin_uid=uids[i],
                direction=-1,
                hops_left=dist - 1,
                outgoing=True
            )
        )

        right_neighbor = (i + 1) % n
        next_incoming[right_neighbor].append(
            Message(
                origin_uid=uids[i],
                direction=+1,
                hops_left=dist - 1,
                outgoing=True
            )
        )

        total_messages += 2

    for i in range(n):
        send_initial_phase_messages(i)

    while winner_uid is None:
        rounds += 1

        incoming = next_incoming
        next_incoming = [[] for _ in range(n)]

        for i in range(n):
            my_uid = uids[i]

            for msg in incoming[i]:
                if msg.outgoing:
                    # якщо власне повідомлення повернулося до ініціатора
                    if msg.origin_uid == my_uid:
                        winner_uid = my_uid
                        winner_phase = phase[i]
                        break

                    # якщо повідомлення слабше за поточний UID - знищуємо
                    if msg.origin_uid < my_uid:
                        continue

                    # якщо бачимо більший UID - вибуваємо з кандидатів
                    active[i] = False

                    if msg.hops_left > 0:
                        next_node = (i + msg.direction) % n
                        next_incoming[next_node].append(
                            Message(
                                origin_uid=msg.origin_uid,
                                direction=msg.direction,
                                hops_left=msg.hops_left - 1,
                                outgoing=True
                            )
                        )
                        total_messages += 1
                    else:
                        # розворот назад
                        next_node = (i - msg.direction) % n
                        next_incoming[next_node].append(
                            Message(
                                origin_uid=msg.origin_uid,
                                direction=-msg.direction,
                                hops_left=0,
                                outgoing=False
                            )
                        )
                        total_messages += 1

                else:
                    # повернення до ініціатора
                    if msg.origin_uid == my_uid:
                        if msg.direction == -1:
                            waiting_left[i] = False
                        elif msg.direction == +1:
                            waiting_right[i] = False
                    else:
                        next_node = (i + msg.direction) % n
                        next_incoming[next_node].append(
                            Message(
                                origin_uid=msg.origin_uid,
                                direction=msg.direction,
                                hops_left=0,
                                outgoing=False
                            )
                        )
                        total_messages += 1

            if winner_uid is not None:
                break

        if winner_uid is not None:
            break

        for i in range(n):
            if active[i] and (not waiting_left[i]) and (not waiting_right[i]):
                phase[i] += 1
                send_initial_phase_messages(i)

    total_phases = winner_phase + 1
    return winner_uid, rounds, total_messages, total_phases


def main():
    print("=== Hirshberg-Sinclair Leader Election in a Ring ===")
    print("1 - Generate random unique UIDs")
    print("2 - Enter UIDs manually")

    choice = input("Choose option (1/2): ").strip()

    if choice == "1":
        n = int(input("Enter number of processes: "))
        uids = generate_unique_uids(n, 1, 999)
    elif choice == "2":
        raw = input("Enter UIDs separated by spaces: ").strip()
        uids = list(map(int, raw.split()))
        if len(set(uids)) != len(uids):
            raise ValueError("UIDs must be unique.")
    else:
        print("Invalid choice.")
        return

    print("\nProcess UIDs in ring order:")
    print(uids)

    winner_uid, rounds, total_messages, total_phases = hs_leader_election(uids)

    print("\n=== Result ===")
    print(f"Winner UID: {winner_uid}")
    print(f"Number of phases: {total_phases}")
    print(f"Number of rounds: {rounds}")
    print(f"Total messages sent: {total_messages}")


if __name__ == "__main__":
    main()