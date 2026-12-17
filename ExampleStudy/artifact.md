# Does the number of reachable shapes determine the odds?

## Abstract

This retrospective check tests the proposed implication that reaching two or more terminal graph shapes guarantees different probabilities under two deletion policies. Shape F refutes that implication.

## Methods

Start with a graph on seven named vertices that needs more than three colors. Delete an edge only when the remaining graph still needs more than three colors. Stop when no such edge remains. Compare choosing a legal edge uniformly at each step with choosing a complete labeled deletion sequence uniformly at the start. Identify final graphs up to relabeling.

The audit grouped outcomes9.csv by graph ID, recomputed the probabilities' equality using rational numbers, then enumerated every legal path of graph 339 directly from its edge list. Each coloring test checked candidate assignments unless it found one that worked. The two terminal shapes were matched to classification.json by explicit vertex permutations.

## Results

Of 377 starting shapes in the saved data, 8 with at most twelve edges and 146 with more edges have at least two reachable terminal shapes. All eight in the first group and 145 in the second show different distributions. The exception is F, which has thirteen edges. An edge such as 12 joins vertices 1 and 2.

- 12 ends at A with probability 1/4 under either rule.
- 15 → 24 ends at B with probability 1/4 under either rule.
- 24 → 15 ends at B with probability 1/4 under either rule.
- 45 ends at A with probability 1/4 under either rule.

Each legal first choice has exactly one completion. Both policies assign probability 1/2 to A and 1/2 to B.

## Limitations

This check recounts the saved table and independently tests the exception. It does not regenerate the full graph census. The initial group was used to generate the rule, so agreement there is not independent evidence. The observations concern terminal shapes, not exact labeled graphs. No literature priority or complexity separation is claimed.

## Conclusion

The number of terminal shapes alone cannot decide whether these policies disagree. A better follow-up is to compare the number of complete paths below each legal first move.
