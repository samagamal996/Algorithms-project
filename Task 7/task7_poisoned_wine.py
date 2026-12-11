# =====================================================================
# Task 7 - Poisoned Wine
# Required technique: Divide and Conquer
#
# Idea: every barrel gets a base-6 "label". Each digit of the label
# tells one tester what to do with that barrel. After 30+ days, the
# pattern of who died and when is read back into the barrel number.
# =====================================================================

# ---------------------------- Constants ------------------------------
N = 1000          # number of barrels
DAYS = 5          # testers taste only on days 0..4, so deaths show on days 30..34
BASE = DAYS + 1   # options per tester: taste on day 0..4, or don't taste = 6
FIRST_DEATH = 30  # a tester dies exactly 30 days after tasting poison
DONT_TASTE = 5    # digit meaning "this tester does not taste this barrel"


# testersNeeded(n)
# Input : n = number of barrels
# Output: the smallest k such that BASE**k >= n
# Role  : helper for the feasibility check in designWineTests
#         (k testers can tell apart at most BASE**k barrels)
# Time  : O(log n)     Space: O(1)
def testersNeeded(n):
    k = 0          # testers counted so far
    reach = 1      # BASE**k = how many barrels k testers can tell apart
    while reach < n:      # stop as soon as reach >= n 
        k += 1            # add one more tester
        reach *= BASE     # each new tester multiplies the possibilities by 6
    return k


# decodeResults(deaths, k)
# Input : deaths = one entry per ACTIVE tester (T1..Tk), in order:
#                  the death day (30..34) or None if he stayed alive
#         k      = number of active testers
# Output: the poisoned barrel's number
# Role  : COMBINE - joins the digits from every level into one number
# Time  : O(k^2) because of list slicing (k is 4, so it is tiny)
# Space : O(k) recursion depth
def decodeResults(deaths, k):
    if k == 0:                       # base case: no digits left, nothing to add
        return 0
    first = deaths[0]                # result of the current tester
    if first is None:                # stayed alive -> digit 5 (don't taste)
        digit = DONT_TASTE
    else:
        digit = first - FIRST_DEATH  # death day - 30 = digit (day 30 -> 0, ..., day 34 -> 4)
    return digit * BASE ** (k - 1) + decodeResults(deaths[1:], k - 1)


# assignActions(lo, hi, level, k, actions)
# Input : [lo, hi) = the range of barrels to solve (hi is excluded)
#         level    = which active tester is splitting now (0 = T1)
#         k        = number of active testers
#         actions  = list with one list per barrel; actions[b][level]
#                    will hold the digit of barrel b for that tester
# Output: nothing returned; it fills `actions` in place
# Role  : DIVIDE (split the range into pieces) + CONQUER (recurse on
#         each piece with the next tester) + BASE CASE (level == k)
# Time  : O(n*k)   Space: O(k) recursion depth (plus the actions table)
def assignActions(lo, hi, level, k, actions):
    if level == k:                          # base case
        return                             
    size = BASE ** (k - 1 - level)          # piece size: 216, 36, 6, 1 for k = 4
    for j in range(BASE):                   # j = digit given to this piece (0..5)
        start = lo + j * size               # where piece j begins
        if start >= hi:                     # no barrels left in this range
            break                           # (digit 5 has no piece for 1000 barrels)
        end = min(start + size, hi)         # last piece may be shorter (136 barrels)
        for b in range(start, end):         # DIVIDE: every barrel in the piece
            actions[b][level] = j           # gets the same digit from this tester
        assignActions(start, end, level + 1, k, actions)   # CONQUER: next tester


# buildSchedule(actions, testers, k)
# Input : actions = table from assignActions: actions[b][level] = digit
#         testers = total number of testers the king has (e.g. 10 or 8)
#         k       = number of ACTIVE testers (the last k of them)
# Output: schedule[t][day] = list of barrels tester t tastes on that day
#         (t = 0..testers-1, day = 0..DAYS-1)
# Role  : output format only (turns digits into a tasting plan)
# Time  : O(n*k)   Space: O(n*k) (each barrel appears in at most k lists)
def buildSchedule(actions, testers, k):
    schedule = [[[] for _ in range(DAYS)] for _ in range(testers)]  # empty plan
    idle = testers - k                       # the first `idle` testers do nothing
    for b in range(len(actions)):            # go over every barrel
        for level in range(k):               # and every active tester's digit
            digit = actions[b][level]
            if digit != DONT_TASTE:          # digit 5 = this tester skips the barrel
                t = idle + level             # active level 0 is tester number `idle`
                schedule[t][digit].append(b) # digit = the day he tastes it
    return schedule


# ------------------------- Function 5 --------------------------------
# simulateTests(schedule, poisoned)
# Input : schedule = output of buildSchedule (schedule[t][day] = barrels)
#         poisoned = the number of the poisoned barrel (we pretend)
# Output: deaths[t] = death day (30..34) of tester t, or None if he lives
# Role  : testing/demo only - it imitates what really happens
# Time  : O(testers * DAYS * n) in the worst case   Space: O(testers)
def simulateTests(schedule, poisoned):
    deaths = []
    for tester_days in schedule:                   # go over every tester
        death = None                               # assume he survives
        for day in range(DAYS):                    # check days 0..4 in order
            if poisoned in tester_days[day]:       # he tastes the poisoned barrel today
                death = FIRST_DEATH + day          # he dies 30 days later
                break                              # only his FIRST poisoned sip matters
        deaths.append(death)
    return deaths


# ------------------------- Function 6 --------------------------------
# designWineTests(testers)
# Input : testers = how many testers the king has (10, 8, 3, ...)
# Output: (possible, schedule, decoder)
#         possible : True if the barrel can always be identified
#         schedule : schedule[t][day] = barrels tester t tastes that day
#         decoder  : a function; give it the deaths of ALL testers and it
#                    returns the poisoned barrel
# Role  : orchestrator (feasibility check, then divide and conquer)
# Time  : O(n*k)   Space: O(n*k)
def designWineTests(testers):
    k = testersNeeded(N)                    # active testers required (4 for 1000)
    if testers < k:                         # BASE**testers < N -> impossible
        return (False, None, None)

    actions = [[None] * k for _ in range(N)]        # one row of k digits per barrel
    assignActions(0, N, 0, k, actions)              # divide and conquer fills the table
    schedule = buildSchedule(actions, testers, k)   # digits -> tasting plan

    def decoder(deaths):                            # deaths has one entry per tester
        return decodeResults(deaths[testers - k:], k)   # skip the idle testers

    return (True, schedule, decoder)


if __name__ == "__main__":
    for testers in (10, 8, 4, 3):
        possible, schedule, decoder = designWineTests(testers)
        print(f"--- {testers} testers: possible = {possible}")
        if not possible:
            continue
        # test 1: one specific poisoned barrel
        deaths = simulateTests(schedule, 487)
        print("poisoned = 487 -> deaths:", deaths, "-> decoded:", decoder(deaths))
        # test 2: check ALL 1000 barrels
        ok = all(decoder(simulateTests(schedule, b)) == b for b in range(N))
        print("all", N, "barrels decoded correctly:", ok)