# CC — The Canadian Criminal Code, Explained

An independent plain-language guide to Canada's Criminal Code. The aim is to make the rules, rights and defences understandable while keeping each explanation connected to its legal sources.

**First draft batch: December 15, 2026.** Seven entries are available below. All are drafts awaiting professional legal review. This project is a public education companion; its explanations are not an official version of the law or advice about a particular case.

## Start reading

| Your question | Provision explained | Coverage |
| --- | --- | --- |
| [Can a defence apply even if it is not written out in the Code?](content/foundations/common-law-defences.md) | 8(3) | Selected subsection |
| [Can someone be convicted for something they did before turning 12?](content/foundations/children-under-twelve.md) | 13 | Statutory age rule |
| [Does not knowing the law excuse an offence?](content/foundations/not-knowing-the-law.md) | 19 | General rule and selected case note |
| [When can I defend myself or someone else?](content/personal-safety/self-defence.md) | 34(1)–(3) | Statutory overview and proof requirements |
| [When can making a threat be a crime?](content/personal-safety/threats.md) | 264.1(1) | Definition and selected case guidance |
| [What counts as assault?](content/personal-safety/assault.md) | 265(1)–(4) | Statutory overview |
| [When can taking or using property be theft?](content/property/theft.md) | 322(1), (3)–(4) | Selected definition and related rules |

An entry's scope tells you exactly what it covers. An omitted topic does not mean there is no law about it. Penalties, other related offences and additional protections are included only when the entry says so.

## Sources and dates

Each entry links to its statute and any court materials used. A date when a source was checked is different from the date through which its legislation was consolidated.

The reproducible inventory uses [Justice Canada's bilingual XML](https://github.com/justicecanada/laws-lois-xml/tree/9c40b2a03bc38be8250ef7f86b1d5699afd08cbe), whose metadata says **current to July 21, 2026**, last amended July 18, 2026. Later Justice Laws section-page checks are recorded separately. The latest official web index observed during this batch displayed November 29, 2026. We do not present the July snapshot as December law.

The pinned XML has **1,696 main-body section records**, including grouped labels, **126 whole-record repeal markers** and **one record for absent section numbers**. These are structural counts, not a count of crimes or provisions currently in force. Appendix material is tracked separately. See [source method and inventory limits](docs/source-method.md).

## Help improve the guide

- [Writing and review standard](CONTRIBUTING.md)
- [Next chapters and completion criteria](docs/roadmap.md)
- [Machine-readable entry register](data/entries.json)
- [Pinned source manifest](data/source-manifest.json)
- [Bilingual section inventory](data/section-inventory.json)

The English draft and the bilingual source inventory are different deliverables. A French plain-language edition and professional bilingual legal review remain to be completed.

## Check the repository

The checks use Python 3.10 or later and the standard library:

```bash
python scripts/check_content.py
python -m unittest discover -s tests -v
```

The checks verify structure, sources, local links, dates and inventory handling. They do not prove that an explanation is legally correct. To reproduce the inventory from the publisher's pinned XML files, follow the [source instructions](docs/source-method.md#reproduce-the-inventory).

## Attribution

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/). Source: Department of Justice Canada, [laws-lois-xml](https://github.com/justicecanada/laws-lois-xml). This independent project is not endorsed by the Government of Canada. See [source attribution](NOTICE.md).
