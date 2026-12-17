import json
import re

with open('downloaded_article/ball_disambiguation.txt', 'r') as file:
    content = file.read()

# print(json.dumps(build_selection_tree(content), indent=4))

tree = {
    "top": {
        "article_name": "",
        "subitems": {
            "A ball is a spherical round object with various uses.": {
                "article_name": "ball",
                "subitems": {}
            }
        }
    },
    "Places": {
        "article_name": "",
        "subitems": {
            "Ball (crater), a crater on the Moon": {
                "article_name": "Ball (crater)",
                "subitems": {}
            },
            "Ball, Cornwall, a hamlet in the north of Cornwall, England, UK": {
                "article_name": "Ball, Cornwall",
                "subitems": {}
            },
            "Ball, Louisiana, a town in Rapides Parish, Louisiana, US": {
                "article_name": "Ball, Louisiana",
                "subitems": {}
            },
            "Balls (mountain range), a mountain range in Madera County, California, US": {
                "article_name": "Balls (mountain range)",
                "subitems": {}
            }
        }
    },
    "People": {
        "article_name": "",
        "subitems": {
            "Ball (surname), a list of people with the surname Ball": {
                "article_name": "Ball (surname)",
                "subitems": {}
            },
            "Balls (gamer), an American League of Legends player": {
                "article_name": "Balls (gamer)",
                "subitems": {}
            },
            "Balls Mahoney, an American professional wrestler": {
                "article_name": "Balls Mahoney",
                "subitems": {}
            },
            "Alastair Balls, a Scottish economist": {
                "article_name": "Alastair Balls",
                "subitems": {}
            },
            "Andrew Balls, a British economist": {
                "article_name": "Andrew Balls",
                "subitems": {}
            },
            "Ed Balls, a British politician": {
                "article_name": "Ed Balls",
                "subitems": {}
            },
            "Jonathan Balls, an English serial killer": {
                "article_name": "Jonathan Balls",
                "subitems": {}
            },
            "Katy Balls, a British journalist": {
                "article_name": "Katy Balls",
                "subitems": {}
            },
            "Mara Balls, a Finnish singer-songwriter": {
                "article_name": "Mara Balls",
                "subitems": {}
            },
            "Michael Balls, a British zoologist": {
                "article_name": "Michael Balls",
                "subitems": {}
            },
            "Norah Balls (1886\u00e2\u20ac\u201c1980), British suffragette, women's rights campaigner, magistrate, councillor": {
                "article_name": "Norah Balls",
                "subitems": {}
            },
            "William Lawrence Balls, a British botanist": {
                "article_name": "William Lawrence Balls",
                "subitems": {}
            }
        }
    },
    "Anatomy": {
        "article_name": "",
        "subitems": {
            "Ball (foot), a bottom part of the foot": {
                "article_name": "Ball (foot)",
                "subitems": {}
            },
            "Balls, a slang word for testicles, which may also apply to chutzpah or bravery": {
                "article_name": "testicle",
                "subitems": {}
            }
        }
    },
    "Arts and entertainment": {
        "article_name": "",
        "subitems": {
            "Film and theatre": {
                "article_name": "",
                "subitems": {
                    "Le Bal (1931 film), a French film": {
                        "article_name": "Le Bal (1931 film)",
                        "subitems": {}
                    },
                    "The Ball (1958 film) (Mingea), a Romanian film": {
                        "article_name": "The Ball (1958 film)",
                        "subitems": {}
                    },
                    "Le Bal (1983 film), an Algerian film": {
                        "article_name": "Le Bal (1983 film)",
                        "subitems": {}
                    },
                    "Balls (film) (Swedish: Farsan), a 2010 Swedish comedy film": {
                        "article_name": "Balls (film)",
                        "subitems": {}
                    },
                    "The Ball (2011), an Australian documentary, runner up for the 2011 AACTA Award for Best Documentary Under One Hour": {
                        "article_name": "AACTA Award for Best Documentary Under One Hour",
                        "subitems": {}
                    },
                    "The Ball (play), a 1632 play by James Shirley": {
                        "article_name": "The Ball (play)",
                        "subitems": {}
                    }
                }
            },
            "Games": {
                "article_name": "",
                "subitems": {
                    "Ball (Game & Watch), a game for the Nintendo Game & Watch": {
                        "article_name": "Ball (Game & Watch)",
                        "subitems": {}
                    },
                    "Ballz, a 1994 fighting game": {
                        "article_name": "Ballz",
                        "subitems": {}
                    },
                    "The Ball (video game), a 2010 video game": {
                        "article_name": "The Ball (video game)",
                        "subitems": {}
                    }
                }
            },
            "Music": {
                "article_name": "",
                "subitems": {
                    "Groups": {
                        "article_name": "",
                        "subitems": {
                            "Balls (rock band), a 1969\u00e2\u20ac\u201c1971 British rock band": {
                                "article_name": "Balls (rock band)",
                                "subitems": {}
                            },
                            "B.A.L.L., a 1987\u00e2\u20ac\u201c1990 American rock band": {
                                "article_name": "B.A.L.L.",
                                "subitems": {}
                            }
                        }
                    },
                    "Albums": {
                        "article_name": "",
                        "subitems": {
                            "Ball (Iron Butterfly album), 1969": {
                                "article_name": "Ball (Iron Butterfly album)",
                                "subitems": {}
                            },
                            "Ball (Widespread Panic album), 2003": {
                                "article_name": "Ball (Widespread Panic album)",
                                "subitems": {}
                            },
                            "Balls (Elizabeth Cook album), 2007": {
                                "article_name": "Balls (Elizabeth Cook album)",
                                "subitems": {}
                            },
                            "Balls (Sparks album), 2000": {
                                "article_name": "Balls (Sparks album)",
                                "subitems": {}
                            },
                            "Balls (EP), by Guttermouth, 1991": {
                                "article_name": "Balls (EP)",
                                "subitems": {}
                            },
                            "Balls, by Napoleon Murphy Brock, 2003": {
                                "article_name": "Napoleon Murphy Brock",
                                "subitems": {}
                            }
                        }
                    },
                    "Songs": {
                        "article_name": "",
                        "subitems": {
                            "\"Ball\" (song), by T.I., 2012": {
                                "article_name": "Ball (song)",
                                "subitems": {}
                            },
                            "\"Ball\", by DJ Khaled from Victory, 2010": {
                                "article_name": "Victory (DJ Khaled album)",
                                "subitems": {}
                            },
                            "\"Ball\", by Susumu Hirasawa from Sword-Wind Chronicle BERSERK Original Soundtrack, 1997": {
                                "article_name": "Berserk (1997 TV series)#Soundtrack",
                                "subitems": {}
                            },
                            "\"The Ball\", from the musical Natasha, Pierre & The Great Comet of 1812, 2012": {
                                "article_name": "Natasha, Pierre & The Great Comet of 1812",
                                "subitems": {}
                            },
                            "\"Balls\", by Black Spiders, 2013": {
                                "article_name": "Black Spiders",
                                "subitems": {}
                            },
                            "\"Un bal\", the second movement of Symphonie fantastique by Hector Berlioz, 1830": {
                                "article_name": "Symphonie fantastique",
                                "subitems": {}
                            }
                        }
                    }
                }
            },
            "Television": {
                "article_name": "",
                "subitems": {
                    "Balls (TV channel), a defunct Filipino sports channel": {
                        "article_name": "Balls (TV channel)",
                        "subitems": {}
                    },
                    "\"The Ball\" (Dynasty 1985), an episode": {
                        "article_name": "The Ball (Dynasty 1985)",
                        "subitems": {}
                    },
                    "\"The Ball\" (Dynasty 1986), an episode": {
                        "article_name": "The Ball (Dynasty 1986)",
                        "subitems": {}
                    },
                    "\"The Ball\" (Kanon), an episode": {
                        "article_name": "The Ball (Kanon)",
                        "subitems": {}
                    },
                    "\"Balls\" (Northern Exposure), an episode": {
                        "article_name": "Balls (Northern Exposure)",
                        "subitems": {}
                    }
                }
            }
        }
    },
    "Brands and enterprises": {
        "article_name": "",
        "subitems": {
            "Ball (St. Paul's Churchyard), an historical bookseller in London": {
                "article_name": "Ball (St. Paul's Churchyard)",
                "subitems": {}
            },
            "Ball Corporation, a U.S. packaging manufacturer and metal can maker": {
                "article_name": "Ball Corporation",
                "subitems": {}
            },
            "Ball Watch Company": {
                "article_name": "Ball Watch Company",
                "subitems": {}
            }
        }
    },
    "Computing and technology": {
        "article_name": "",
        "subitems": {
            "BALL (Biochemical Algorithms Library), a versatile set of C++ classes for molecular modelling": {
                "article_name": "BALL",
                "subitems": {}
            },
            "Blog Assisted Language Learning, an application of computer-assisted language learning": {
                "article_name": "Blog Assisted Language Learning",
                "subitems": {}
            }
        }
    },
    "Schools": {
        "article_name": "",
        "subitems": {
            "Ball High School, a public secondary school in Galveston, Texas, US": {
                "article_name": "Ball High School",
                "subitems": {}
            },
            "Ball State University, Muncie, Indiana, US": {
                "article_name": "Ball State University",
                "subitems": {}
            }
        }
    },
    "Social gatherings": {
        "article_name": "",
        "subitems": {
            "Ball (dance event)": {
                "article_name": "Ball (dance event)",
                "subitems": {}
            },
            "The Ball (event), a NYC Jewish singles event on Christmas Eve": {
                "article_name": "The Ball (event)",
                "subitems": {}
            }
        }
    },
    "Sports": {
        "article_name": "",
        "subitems": {
            "Ball (rhythmic gymnastics)": {
                "article_name": "Ball (rhythmic gymnastics)",
                "subitems": {}
            },
            "Bandy ball": {
                "article_name": "Bandy ball",
                "subitems": {}
            },
            "Baseball (ball), the physical object": {
                "article_name": "Baseball (ball)",
                "subitems": {
                    "Ball (baseball statistics), a pitch outside the strike zone and not swung at by the batter": {
                        "article_name": "Ball (baseball statistics)",
                        "subitems": {}
                    }
                }
            },
            "Basketball (ball)": {
                "article_name": "Basketball (ball)",
                "subitems": {}
            },
            "Billiard ball": {
                "article_name": "Billiard ball",
                "subitems": {}
            },
            "Bowling ball": {
                "article_name": "Bowling ball",
                "subitems": {}
            },
            "Cricket ball, the physical object": {
                "article_name": "Cricket ball",
                "subitems": {
                    "Ball (cricket) or delivery, a single action of bowling": {
                        "article_name": "Ball (cricket)",
                        "subitems": {}
                    }
                }
            },
            "Football (ball)": {
                "article_name": "Football (ball)",
                "subitems": {
                    "Ball (association football)": {
                        "article_name": "Ball (association football)",
                        "subitems": {}
                    },
                    "Gaelic ball": {
                        "article_name": "Gaelic ball",
                        "subitems": {}
                    },
                    "Ball (gridiron football)": {
                        "article_name": "Ball (gridiron football)",
                        "subitems": {}
                    },
                    "Rugby ball": {
                        "article_name": "Rugby ball",
                        "subitems": {}
                    }
                }
            },
            "Golf ball": {
                "article_name": "Golf ball",
                "subitems": {}
            },
            "Lacrosse ball": {
                "article_name": "Lacrosse ball",
                "subitems": {}
            },
            "Pickleball, the ball used in the game": {
                "article_name": "Pickleball#Ball",
                "subitems": {
                    "Ball!, a warning of an errant ball on the court": {
                        "article_name": "Ball!",
                        "subitems": {}
                    }
                }
            },
            "Tennis ball": {
                "article_name": "Tennis ball",
                "subitems": {}
            },
            "Volleyball (ball)": {
                "article_name": "Volleyball (ball)",
                "subitems": {}
            },
            "Water polo ball, used in Waterpolo and Canoe polo": {
                "article_name": "Water polo ball",
                "subitems": {}
            }
        }
    },
    "Other uses": {
        "article_name": "",
        "subitems": {
            "Ball (bearing), special highly spherical and smooth balls, most commonly used in ball bearings": {
                "article_name": "Ball (bearing)",
                "subitems": {}
            },
            "Ball (mathematics), the solid interior of a sphere": {
                "article_name": "Ball (mathematics)",
                "subitems": {}
            },
            "Times Square Ball or the Ball": {
                "article_name": "Times Square Ball",
                "subitems": {}
            },
            "Round shot or cannonball or ball, a round projectile fired from guns and cannons": {
                "article_name": "Round shot",
                "subitems": {}
            }
        }
    },
    "See also": {
        "article_name": "",
        "subitems": {
            "Bawl (disambiguation)": {
                "article_name": "Bawl (disambiguation)",
                "subitems": {}
            },
            "Bawls, a high-caffeine soft drink": {
                "article_name": "Bawls",
                "subitems": {}
            },
            "Thermoball, a swarm of insects (especially bees) in collective defense against larger insects, such as predatory wasps": {
                "article_name": "Thermoball",
                "subitems": {}
            },
            ":Category:Balls, an index of game balls and other types of round balls": {
                "article_name": "Category:Balls",
                "subitems": {}
            }
        }
    }
}

def build_selection_tree(wikitext: str) -> list:
    """Translates parsed Wikitext lines into the selection_tree."""

    def parse_line(line: str, in_top_section: bool) -> tuple[str, int, str, str]:

        def clean_display_text(unclean_display_text: str) -> str:
            return re.sub(r"'{2,5}", "", unclean_display_text).strip()
        
        def extract_display_text_and_article(raw_text: str) -> tuple[str, str]:

            if dbl_squ_bracket_line := re.search(r'\[\[(?P<article>.*?)(?:\|(?P<display>.*?))?\]\]', raw_text):
                dbl_squ_bracket_line_article = dbl_squ_bracket_line.group("article")
                display = dbl_squ_bracket_line.group("display") or dbl_squ_bracket_line_article
                dbl_squ_bracket_line_display = raw_text.replace(
                    dbl_squ_bracket_line.group(),
                    clean_display_text(display)
                )
                return dbl_squ_bracket_line_display.lstrip("*").strip(), dbl_squ_bracket_line_article

            if dbl_cur_bracket_line := re.search(r'^\*\s\{\{((?P<left>.*?)\|(?P<right>.*?))\}\}', raw_text):
                article = dbl_cur_bracket_line.group(1)
                left = dbl_cur_bracket_line.group("left")
                right = dbl_cur_bracket_line.group("right")

                if left == "look from":
                    return f"All page titles beginning with {right}", article
                elif left == "in title":
                    return f"All page titles containing {right}", article

            if heading := re.search(r'=+(.*?)=', raw_text):
                return heading.group(1), ""

        def count_depth(raw_text: str) -> int:

            count = 0
            for ch in raw_text:
                if ch == raw_text[0]:
                    count += 1
                else:
                    break

            if raw_text[0] == "=":
                _depth = count - 2
            elif raw_text[0] == "*":
                _depth = count
            return _depth

        line = line.strip()
        if not line:
            return None

        inline_depth = 0
        if in_top_section:
            sentence_with_dbl_squ_bracket_pattern = r'[^.?!\n]*(?P<dbl_squ_bracket>\[\[.*?\]\]).*?(?=[.?!:]|$)'
            sentence_with_dbl_squ_bracket_match = re.search(sentence_with_dbl_squ_bracket_pattern, line)
            if sentence_with_dbl_squ_bracket_match:
                top_section_line = sentence_with_dbl_squ_bracket_match.group().strip()
                node_type = "BULLET"
                inline_depth = 1
                if top_section_line.startswith('*'):
                    top_section_line = top_section_line.lstrip("*").strip()
                    inline_depth = count_depth(line)
                display_text, article = extract_display_text_and_article(sentence_with_dbl_squ_bracket_match.group("dbl_squ_bracket"))
                display_text = top_section_line.replace(
                    sentence_with_dbl_squ_bracket_match.group("dbl_squ_bracket"),
                    display_text
                )
                display_text = clean_display_text(display_text)
            else:
                return None

        else:
            if line.startswith('=') and line.endswith('='):
                node_type = "HEADING"
                inline_depth = count_depth(line)

            elif line.startswith('*'):
                node_type = "BULLET"
                inline_depth = count_depth(line)

            else:
                return None

            display_text, article = extract_display_text_and_article(line)     
            display_text = clean_display_text(display_text)       

        return (node_type, inline_depth, display_text, article)

    top_section_pattern = r'^\{\{wiktionary(?:\|.*)?\}\}$(.*?)^\{\{toc\s*right\}\}$'
    match = re.search(top_section_pattern, wikitext, re.DOTALL | re.IGNORECASE | re.MULTILINE)

    if match:
        top_section = match.group()
        toc_text = wikitext[match.end():]
    else:
        top_section = ""
        toc_text = wikitext

    _selection_tree = []
    current_depth = 0

    sections = []
    if top_section:
        _selection_tree.append(("HEADING", 0, "top", ""))
        sections.append((top_section, True))
    sections.append((toc_text, False))

    for text_block, is_top in sections:
        for line in text_block.splitlines():
            parsed = parse_line(line, is_top)
            if parsed is None:
                continue
            node_type, depth, *rest = parsed
            if node_type == "HEADING":
                current_depth = depth
            if node_type == "BULLET":
                depth += current_depth
            _selection_tree.append((node_type, depth, *rest))
    
    return _selection_tree

selection_tree = build_selection_tree(content)
# for branch in selection_tree:
#     print(branch)

def display_selection_screen(_selection_tree: list):
    if _selection_tree is None:
        print("Error")

    id = 1
    indent = "  "
    for branch in _selection_tree:
        *rest, _article = branch
        if _article:
            id += 1
    num_of_digits_of_max_id = len(str(id))
    formatted_id = f"[{id:>{num_of_digits_of_max_id}}]"

    id = 1
    for branch in _selection_tree:
        _node_type, _depth, _display_text, _article = branch
        formatted_id = f"[{id:>{num_of_digits_of_max_id}}]"

        if _node_type == "HEADING":
            print((indent * _depth) + _display_text)
            continue
        if _node_type == "BULLET":
            if _article:
                print(f'{indent * _depth}- {formatted_id} {_display_text}')
                id += 1
            else:
                print(f'{indent * _depth}- {_display_text}')

display_selection_screen(selection_tree)