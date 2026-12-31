# Cropping a larger HJSW board

The baseline takes the better of the stored lookup (itself including padding and corner crops) and the HJSW board at the largest odd prime p with 2p ≤ n. The proposed extra step uses the next larger odd prime with 2p ≤ 1,000,000 and crops that 2p board. We tested the four corner crops. The top-left crop achieved every relevant improvement, so the verifier only needs that one. We make no assertion that optimizing the corner or testing only this prime is globally best.

For p=2h+1, y=1,…,p−1, set a=(y⁻¹+h) mod p and b=y−1. If b<h take (a,b),(a+p,b); otherwise take (a,b+p),(a+p,b+p). Add the point with x=a if a<h and a+p otherwise, using the other row. This is the existing [catalogue generator](https://thomasprellberg.github.io/ntil/hjsw.js), not a new base construction. Keeping x,y<n cannot introduce a collinear triple.

For depth d=2p−n each point (X,Y) is lost for the first time at d=2p−max(X,Y). Only the right and bottom strips as deep as the gap to the preceding board are relevant. Recover each affected group from its row or column, deduplicate, and accumulate the loss histogram. Compare 3(p−1) minus cumulative loss with the original bound. A proof of the base layout is in PROOF.md. In the combined table, 362,870 winning rows use this automatic rule. Another 3,140 use the explicit extensions.
