# Defects
- QO-REAL-01 (fixed in 1.1.1): format 1/2 rollback previously treated a skill name anywhere in a path as ownership. A deliberately changed receipt could delete an unrelated file. Native audit and independent disposable filesystem reproduction confirmed this. Exact payload ownership, journal/plan checks and regression coverage added.
- Unknown native model behavior remains unverified; see qualification evidence.

- QO-REAL-02 (fixed for silent recovery in 1.1.2): a legacy receipt could be forged to claim a pre-existing byte-identical payload file was created. A one-time exact preview and hash-bound confirmation is required for legacy rollback. Current format 3 automatic recovery unchanged.
