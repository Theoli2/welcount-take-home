# Decisions

## Q1: what happens if the settled amount is higher than the available balance ?
We update the account balance to negative. From my understanding, the payment would still go through in a real life event, so there would just be a difference between the real account balance and what we display if we dont. That would break the trust a client have in the bank, but it would also be broken if we dont update the balance, so I rejected this second option as I personnaly think a client would prefer to be aware of his own financiary situation.
