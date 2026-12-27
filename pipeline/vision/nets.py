"""The nets that closed the bay in the summer of 1943, as positions on our grid. For the harbour at war only: nothing shows that they lay there before June 1940.

Source: air photograph G 6106/D1 of August 1943 (Mediterranean interpretation unit), "Portolago Bay, Leros I.", on which the interpreters drew every boom.
The war diary of September 1943 has nets at Portolago, Partheni and Blefuti as well (EVIDENCE Q08).
Laid on the grid by 24 points that can still be seen today: cliffs, quays, jetties and the clearings of five oil tanks. With one point left out, the others
place it within 20 to 25 m (median); the worst is 59 m. The mouth net ends of its own accord at the tip of the Cazzuni spit and on the southern head.

Not known yet, and so not drawn: size of the rings, floats, spacing, depth, the gate (asked of Antigravity, briefs/antigravity.md, Team 2)."""

LINES = {
    "mouth": [(455, -5816), (520, -5863), (629, -5906), (729, -5969), (794, -6067)],
    "mouth, west arm": [(794, -6067), (793, -6158), (789, -6185)],
    "mouth, east arm": [(794, -6067), (884, -6141)],
    "inner, southern shore": [(1022, -5961), (1121, -5838), (1190, -5953), (1255, -6024)],
    "inner, middle": [(913, -5533), (949, -5590), (1035, -5676)],
    "long, across the bay": [(1074, -5009), (1121, -5131), (1170, -5259), (1295, -5215), (1409, -5172), (1530, -5122), (1651, -5082)],
    "oil tanks": [(1860, -5510), (1780, -5574), (1802, -5679)],
    "berth by the floating dock, north": [(2161, -5506), (2267, -5511)],
    "berth by the floating dock, south": [(2162, -5536), (2262, -5554)],
    "eastern berth, north": [(2396, -5371), (2500, -5374)],
    "eastern berth, south": [(2388, -5420), (2524, -5423)],
}
DOCK = [(2153, -5593), (2248, -5601)]       # the floating dock, about 96 m on the picture


def along(line, every):
    """Points every so many metres along one of the lines, both ends included."""
    from math import hypot
    points, rest = [line[0]], every
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        long, at = hypot(bx - ax, by - ay), 0.0
        while long - at >= rest:
            at, rest = at + rest, every
            points.append((ax + (bx - ax) * at / long, ay + (by - ay) * at / long))
        rest -= long - at
    if hypot(points[-1][0] - line[-1][0], points[-1][1] - line[-1][1]) > every * 0.3:
        points.append(line[-1])
    return points
