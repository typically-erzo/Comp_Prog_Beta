# =====================================================================
#  DRACULA SPAWNS - A two-player vampire duel (command line)
#
#  Program rules followed:
#    * uses functions
#    * uses lists
#    * no loop-control statements (loop conditions decide when to stop)
#    * no computation shortcuts (every update is written out in full)
# =====================================================================


# ---------------------------------------------------------------------
#  GAME DATA (lists)
#  Index 0 to 4 matches moves A to E
# ---------------------------------------------------------------------
MOVE_LETTERS = ["A", "B", "C", "D", "E"]

MOVE_NAMES = [
    "Dagger Slash",
    "Vampiric Claws",
    "Dodge: Bat Form",
    "Drain Life",
    "Do nothing"
]

MOVE_DESCRIPTIONS = [
    "10 damage; energy: 6",
    "40 damage; energy: 25",
    "nullifies incoming attack; energy: 10",
    "deals 6 damage then heals self by 10; energy: 13",
    "energy: 0"
]

MOVE_DAMAGE = [10, 40, 0, 6, 0]
MOVE_HEAL = [0, 0, 0, 10, 0]
MOVE_COST = [6, 25, 10, 13, 0]

DODGE_INDEX = 2
DRAIN_INDEX = 3
NOTHING_INDEX = 4

# Rest values: index 0 = partial rest, index 1 = full rest
REST_HEALTH = [20, 25]
REST_ENERGY = [13, 20]

# Opponent lookup: the opponent of player index 0 is 1, and vice versa
OPPONENT = [1, 0]

STARTING_HEALTH = 100
STARTING_ENERGY = 50
ENERGY_CAP = 50
ROUNDS_PER_NIGHT_CYCLE = 3


# =====================================================================
#  CHECKPOINT 1: GAME START
# =====================================================================
def show_instructions():
    print("Welcome Vampire Spawn!")
    print("Fight for the right to ascend into a Vampire Lord")
    print("Attempt to knock out your opponent.")
    print("Use your vampiric moves to outsmart your opponent.")
    print("")

    print("How to play:")
    print("- Each player starts with 100 health and 50 energy.")
    print("- Every round, Player 1 and then Player 2 pick a move (A to E).")
    print("- Moves cost energy. At 0 energy you cannot act until you rest.")
    print("- After every 3 rounds both vampires rest and recover.")
    print("- The first player to reach 0 health or below is knocked out.")
    print("")


def ask_name(label):
    name = ""

    while name == "":
        name = input(label + ": ").strip()

        if name == "":
            print("Name cannot be empty. Please try again.")

    return name


def get_player_names():
    print("Players, enter your names...")

    names = []
    names.append(ask_name("Player 1"))
    names.append(ask_name("Player 2"))

    print("")
    return names


def show_status(names, health, energy):
    print("==========")
    print("Player Status")
    print("----------")

    print("Player 1 (" + names[0] + ")")
    print("Health: " + str(health[0]))
    print("Energy: " + str(energy[0]))
    print("----------")

    print("Player 2 (" + names[1] + ")")
    print("Health: " + str(health[1]))
    print("Energy: " + str(energy[1]))
    print("==========")


def show_moves():
    print("Available Moves:")

    index = 0

    while index < len(MOVE_LETTERS):
        print(MOVE_LETTERS[index] + ". " + MOVE_NAMES[index]
              + " (" + MOVE_DESCRIPTIONS[index] + ")")
        index = index + 1


# =====================================================================
#  CHECKPOINT 2: INVALID PLAYER MOVE INPUT
# =====================================================================
def find_move_index(text):
    """Return 0-4 when text is A, B, C, D or E, otherwise -1."""
    found = -1
    index = 0

    while index < len(MOVE_LETTERS):
        if MOVE_LETTERS[index] == text:
            found = index

        index = index + 1

    return found


def ask_move(player_index, names):
    prompt = "Player " + str(player_index + 1) + " (" + names[player_index] + "): "
    move_index = -1

    while move_index == -1:
        # .upper() lets small letters such as "a" count as "A"
        text = input(prompt).upper()
        move_index = find_move_index(text)

        if move_index == -1:
            print("Wrong Input. A, B, C, D, or E only.")

    return move_index


def get_move(player_index, names, energy):
    """Ask for a move, or force 'Do nothing' when the player has 0 energy."""
    chosen = NOTHING_INDEX

    if energy[player_index] == 0:
        print("Player " + str(player_index + 1) + " (" + names[player_index]
              + ") has no more energy. Skipping this turn...")
    else:
        chosen = ask_move(player_index, names)

    return chosen


# =====================================================================
#  CHECKPOINT 3: GAME FLOW (rounds, rest, draw, try again)
# =====================================================================
def spend_energy(energy, player_index, cost):
    remaining = energy[player_index] - cost

    if remaining < 0:
        remaining = 0

    energy[player_index] = remaining


def resolve_round(names, moves, health, energy):
    """Apply both moves at the same time and print what happened."""
    damage_taken = [0, 0]
    healed = [0, 0]

    # Step 1: work out the effects (a dodge cancels damage AND drain healing)
    player = 0

    while player < 2:
        opponent = OPPONENT[player]
        move = moves[player]

        if moves[opponent] != DODGE_INDEX:
            damage_taken[opponent] = MOVE_DAMAGE[move]
            healed[player] = MOVE_HEAL[move]

        player = player + 1

    # Step 2: print the effects in the order shown in the sample runs
    print("Move Effects:")
    player = 0

    while player < 2:
        opponent = OPPONENT[player]
        move = moves[player]

        label = "Player " + str(player + 1) + " (" + names[player] + ")"
        opp_label = "Player " + str(opponent + 1) + " (" + names[opponent] + ")"

        print(label + " chooses " + MOVE_NAMES[move] + ".")
        print(label + " uses " + str(MOVE_COST[move]) + " energy.")
        print(opp_label + " received " + str(damage_taken[opponent]) + " damage.")

        if move == DRAIN_INDEX:
            print(label + " heals for " + str(healed[player]) + " health.")

        player = player + 1

    # Step 3: update the player variables
    player = 0

    while player < 2:
        spend_energy(energy, player, MOVE_COST[moves[player]])
        health[player] = health[player] - damage_taken[player] + healed[player]

        # Health never shows below 0 (checked AFTER healing is added, so
        # Drain Life can still save a player who hit 0 mid-combat)
        if health[player] < 0:
            health[player] = 0

        player = player + 1


def rest_players(names, health, energy):
    print("")
    print("3 nights have passed. Both vampire spawns shall rest...")

    player = 0

    while player < 2:
        # kind 1 = full rest, kind 0 = partial rest (only when energy is 0)
        kind = 1

        if energy[player] == 0:
            kind = 0

        number = str(player + 1)

        if kind == 1:
            print("Player " + number + " " + names[player]
                  + " is able to have a complete rest.")
        else:
            print("Player " + number + " " + names[player]
                  + " is too tired, and can only rest partially...")

        health[player] = health[player] + REST_HEALTH[kind]
        energy[player] = energy[player] + REST_ENERGY[kind]

        if energy[player] > ENERGY_CAP:
            energy[player] = ENERGY_CAP

        print("Player " + number + " " + names[player] + " heals for "
              + str(REST_HEALTH[kind]) + " and replenishes "
              + str(REST_ENERGY[kind]) + " energy.")

        player = player + 1


def check_result(health):
    """Return 'none', 'draw', 'p1' (Player 1 wins) or 'p2' (Player 2 wins)."""
    result = "none"

    if health[0] <= 0 and health[1] <= 0:
        result = "draw"
    elif health[1] <= 0:
        result = "p1"
    elif health[0] <= 0:
        result = "p2"

    return result


def announce_result(result, names):
    if result == "draw":
        print("Draw! Nobody ascends to a Vampire Lord...")
    elif result == "p1":
        print("Player 1 " + names[0] + " wins! Player 1 ascends to a Vampire Lord...")
    else:
        print("Player 2 " + names[1] + " wins! Player 2 ascends to a Vampire Lord...")


def play_battle(names):
    health = [STARTING_HEALTH, STARTING_HEALTH]
    energy = [STARTING_ENERGY, STARTING_ENERGY]

    night = 1
    cycle = 1
    rounds = 0
    result = "none"

    while result == "none":
        print("=== Night " + str(night) + " (Rest Cycle " + str(cycle)
              + ", Round " + str(rounds + 1) + ") ===")
        show_status(names, health, energy)
        print("")

        show_moves()
        print("")

        print("Players, what are your moves?")
        print("Please enter A, B, C, D, or E only")

        moves = []
        moves.append(get_move(0, names, energy))
        moves.append(get_move(1, names, energy))
        print("")

        resolve_round(names, moves, health, energy)
        rounds = rounds + 1
        result = check_result(health)

        # The game result is checked BEFORE the rest mechanic
        if result == "none":
            if rounds == ROUNDS_PER_NIGHT_CYCLE:
                rest_players(names, health, energy)
                rounds = 0
                cycle = cycle + 1

            night = night + 1
            print("")

    print("")
    show_status(names, health, energy)
    announce_result(result, names)
    print("")

    return result


def ask_play_again():
    print("Would you like to Play Again?")
    answer = input("Type (Y) to Play Again: ")
    print("")

    return answer == "Y" or answer == "y"


def main():
    show_instructions()
    names = get_player_names()

    again = True

    while again:
        print("Let the duel between " + names[0] + " and " + names[1] + " begin!")
        print("")

        play_battle(names)
        again = ask_play_again()

    print("Thanks for playing!")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("")
        print("Game ended.")
        