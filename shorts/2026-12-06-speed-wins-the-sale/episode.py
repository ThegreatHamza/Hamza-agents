"""Speed Wins the Sale — business + automation + AI. Reference episode for comic-shorts-maker."""
import os
from comic import *

TITLE = "Speed wins the sale"
SCRIPT = open(os.path.join(os.path.dirname(__file__), 'voice_script.txt')).read()

AMINA = dict(hair='hijab', hair_color=PURPLE, shirt=hexc('#E0457B'))
CUSTOMER = dict(hair='spiky', shirt=hexc('#2E9E57'))


def build(tl):
    pages = []

    # 1 — hook: meet the character
    pg = Page(tl.at("meet amina"), transition='cut'); pages.append(pg)
    p = pg.panel(layout('full')[0], SKY, anim='slam')
    p.add(Caption("Meet Amina.", t=pg.start),
          Character(0.42, 1.0, t=pg.start, size=2.0, expr='happy', **AMINA),
          Icon('store', 0.78, 0.2, t=tl.at("small online shop"), size=0.3, text='AMINA SHOP'))

    # 2 — the problem, 4 panels
    pg = Page(tl.at("at nine at night")); pages.append(pg)
    r = layout('2x2')
    p = pg.panel(r[0], PURPLE)
    p.add(Caption("9:00 PM", t=pg.start),
          Icon('phone', 0.45, 0.6, t=tl.at("a customer messages"), size=0.72, text='Is this still in stock?'),
          Icon('bell', 0.82, 0.3, t=tl.at("is this still"), size=0.22, badge=1))
    t2 = tl.at("amina sees it")
    p = pg.panel(r[1], SKY, t=t2)
    t_late = tl.at("too late")
    p.add(Caption("Next morning", t=t2),
          Character(0.42, 1.0, t=t2, size=1.45, expr='neutral', exprs=[(t_late, 'shock')], hold='phone',
                    sweat=t_late, **AMINA))
    p = pg.panel(r[2], ORANGE, t=t_late)
    p.add(SpeedLines(t=t_late), Sfx("Too late!", 0.5, 0.5, t=t_late, size=0.2))
    t3 = tl.at("he already bought")
    p = pg.panel(r[3], GREEN, t=t3)
    p.add(Caption("Competitor", t=t3),
          Character(0.36, 1.0, t=t3, size=1.35, expr='happy', **CUSTOMER),
          Icon('cart', 0.8, 0.7, t=t3 + 0.3, size=0.3),
          Bubble("Got it!", 0.66, 0.26, t=tl.at("somewhere else"), tail=(0.45, 0.42)))

    # 3 — sound familiar
    pg = Page(tl.at("sound familiar")); pages.append(pg)
    p = pg.panel(layout('full')[0], PINK)
    p.add(Bubble("Sound familiar?", 0.55, 0.2, t=pg.start + 0.1, tail=(0.5, 0.42)),
          Character(0.5, 1.0, t=pg.start, size=1.8, expr='sad', **AMINA))

    # 4 — the data
    pg = Page(tl.at("a harvard business review")); pages.append(pg)
    p = pg.panel(layout('full')[0], CREAM)
    t_hour = tl.at("within an hour")
    t7 = tl.at("nearly seven times")
    p.add(Caption("Harvard Business Review", t=pg.start),
          Icon('doc', 0.22, 0.24, t=pg.start + 0.2, size=0.26, text='STUDY'),
          Icon('clock', 0.75, 0.24, t=t_hour, size=0.26, label='under 1 hour'),
          Counter(0.5, 0.5, t=t7, t_end=t7 + 0.9, v0=1, v1=7, suffix='X', size=0.34),
          Bars(0.5, 0.92, [1, 7], t=tl.at("more likely"), w=0.6, h=0.25, colors=[GREY, GREEN],
               labels=['LATE', 'FAST']))

    # 5 — the fix: one automation, 3 stacked panels
    pg = Page(tl.at("so amina built")); pages.append(pg)
    r = layout('3x1')
    p = pg.panel(r[0], BLUE)
    p.add(Caption("The fix: one automation", t=pg.start),
          Icon('flow', 0.5, 0.58, t=pg.start + 0.4, size=0.8, labels=['Message', 'AI', 'Reply']))
    tl.find("new message comes in")
    t_ai = tl.at("ai writes the reply")
    p = pg.panel(r[1], PURPLE, t=t_ai)
    p.add(Caption("AI writes", t=t_ai),
          Icon('robot', 0.25, 0.58, t=t_ai, size=0.3),
          Icon('laptop', 0.68, 0.58, t=t_ai + 0.2, size=0.42, text='Yes! In stock. Want me to reserve it?',
               type_t=(t_ai + 0.3, t_ai + 1.6)))
    m_sec = tl.find("gets an answer in seconds")
    t_sec = m_sec.start
    p = pg.panel(r[2], TEAL, t=t_sec)
    t_mid = tl.at("even at midnight")
    p.add(Caption("Instant answer", t=t_sec),
          Sfx("Seconds!", 0.36, 0.6, t=m_sec.of("seconds"), size=0.11, burst_color=YELLOW, color=RED),
          Icon('clock', 0.78, 0.52, t=t_mid, size=0.26, label='midnight'))

    # 6 — result
    pg = Page(tl.at("amina sleeps")); pages.append(pg)
    r = layout('2x1')
    p = pg.panel(r[0], NAVY)
    p.add(Caption("Amina sleeps", t=pg.start),
          Character(0.5, 1.0, t=pg.start, size=1.2, expr='tired', zzz=True, **AMINA))
    t_sell = tl.at("her shop keeps selling")
    p = pg.panel(r[1], GREEN, t=t_sell)
    p.add(Caption("The shop keeps selling", t=t_sell),
          Icon('store', 0.3, 0.6, t=t_sell, size=0.36, text='AMINA SHOP'),
          Icon('chart_up', 0.75, 0.6, t=t_sell + 0.3, size=0.3),
          Icon('coin', 0.55, 0.3, t=t_sell + 0.5, size=0.14))

    # 7 — payoff + CTA
    pg = Page(tl.at("speed wins")); pages.append(pg)
    p = pg.panel(layout('full')[0], BLUE)
    t_sale = tl.at("the sale")
    t_follow = tl.at("follow")
    p.add(SpeedLines(t=pg.start),
          BigText(["Speed wins", "the sale."], 0.5, 0.19, t=pg.start, times=[pg.start, t_sale]),
          Character(0.5, 1.0, t=pg.start, size=1.2, expr='excited', **AMINA),
          Sfx("Follow!", 0.5, 0.5, t=t_follow, size=0.12, rot=6))
    return pages
