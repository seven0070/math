# When do two ways of sampling agree?

## Abstract

In a finite two-stage experiment, first choose a branch uniformly and then a leaf uniformly within it. Alternatively, choose a leaf uniformly from the whole tree. Compare the chance of seeing label A. Different branch sizes can still yield agreement.

## Methods

Let k be the number of branches. Branch i has nᵢ leaves, with nᵢ greater than zero. Exactly aᵢ of them carry label A. Write rᵢ = aᵢ / nᵢ. Choosing a branch first gives the ordinary mean of r. Choosing a leaf directly gives the sum of a divided by the sum of n, or mean(nr) / mean(n).

Subtract the first probability from the second. The difference is [mean(nr) − mean(n) mean(r)] / mean(n). The numerator is the population covariance across equally weighted branches. Therefore the rules agree for label A exactly when that covariance is zero.

## Results

Renaissance enumerated 41,356 ordered tables of counts using two, three or four branches, each with one to four leaves. Each feasible count of A labels was included once per branch. The two probabilities agreed on 3,888 tables and differed on 37,468. In 1,962 tables they agreed even though both branch sizes and within-branch rates varied. The identity held with exact fractions throughout.

For sizes (1, 2, 3) and A counts (1, 0, 3), the branch-first average of (1, 0, 1) is 2/3. Four of six leaves carry A, also 2/3. Change the last A count to 2. The answers become 5/9 and 1/2.

## Limitations

These counts describe ordered count tables, not a random sample of all labeled trees. The identity follows algebraically. The enumeration checks the code over a bounded domain. In a deeper tree a sequence of local choices need not be uniform over leaves within a branch. Applying this formula to those choices requires a separate justification.

## Conclusion

For binary labels, matching the probability of A also matches the probability of its complement. With more labels the condition must hold for each label. Equality for one label alone does not imply identical distributions. No claim of novelty or resolution of P versus NP is made.
