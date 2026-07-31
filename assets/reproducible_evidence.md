# Reproducible Execution Evidence

## Test Command
```text
$ python -m pytest -q
.....                                                                    [100%]
5 passed in 0.11s
```

## Demo Run
```text
$ python main.py
============================================================
  TODAY'S SCHEDULE for Michelle
============================================================
  08:00 AM  |  Rex      Morning Walk (30 min) [daily]
          why: medium priority, fixed 08:00 AM slot, repeats daily
  08:15 AM  |  Mia      Litter Change (10 min)
          why: medium priority, fixed 08:15 AM slot
          !! time conflict with: Morning Walk
  12:30 PM  |  Mia      Feeding (10 min) [daily]
          why: high priority, fixed 12:30 PM slot, repeats daily
  03:15 PM  |  Rex      Vet Visit (45 min)
          why: high priority, fixed 03:15 PM slot
============================================================
```
