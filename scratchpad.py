import json
import re

def _extract_text_and_article(raw_text: str) -> tuple[str, str]:
    """
    Extracts the target article name (left of pipe) and builds clean
    display text (retaining right of pipe and stripping Wikitext markup).
    """
    link_match = re.search(r"\[\[([^|\]]+)(?:\|([^\]]+))?\]\]", raw_text)
    article_name = link_match.group(1).strip() if link_match else ""
    if article_name.startswith(":"):
        article_name = article_name.lstrip(":")

    display_text = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", raw_text)
    display_text = display_text.replace("[[", "").replace("]]", "")

    display_text = display_text.replace("'''", "").replace("''", "").strip()

    return display_text, article_name


def parse_line(line: str, in_top_section: bool = False) -> tuple[str, int, str, str] | None:
    """
    Parses a line of Wikitext into (node_type, level, display_text, article_name).
    Returns None for lines that should be excluded from selection_tree.
    """
    line = line.strip()
    if not line:
        return None

    # 1. Headings (e.g., ==Places==, ===Music===)
    if line.startswith("=") and line.endswith("="):
        level = len(line) - len(line.lstrip("="))
        display_text = line.strip("= ").strip()
        return ("heading", level, display_text, "")

    # 2. Bullet points (e.g., * [[Baseball (ball)]], ** [[Ball (baseball statistics)]])
    if line.startswith("*"):
        if "{{" in line and "}}" in line:
            return None

        level = len(line) - len(line.lstrip("*"))
        raw_text = line.lstrip("* ").strip()
        display_text, article_name = _extract_text_and_article(raw_text)
        return ("bullet", level, display_text, article_name)

    if in_top_section and "[[" in line and "]]" in line:
        display_text, article_name = _extract_text_and_article(line)
        return ("top_item", 1, display_text, article_name)

    return None


def build_selection_tree(wikitext: str) -> dict:
    """Translates parsed Wikitext lines into the nested selection_tree."""
    selection_tree = {}

    heading_stack = [(0, selection_tree)]
    bullet_stack = []
    in_top_section = False

    for raw_line in wikitext.splitlines():
        stripped = raw_line.strip()

        if re.match(r"^\{\{\s*wiktionary\b.*?\}\}$", stripped, re.IGNORECASE):
            in_top_section = True
            continue

        if re.match(r"^\{\{\s*toc\s*right\s*\}\}$", stripped, re.IGNORECASE):
            in_top_section = False
            continue

        parsed = parse_line(stripped, in_top_section=in_top_section)
        if not parsed:
            continue

        node_type, level, display_text, article_name = parsed

        if node_type == "heading" and in_top_section:
            in_top_section = False

        new_node = {
            "article_name": article_name,
            "subitems": {},
        }

        if node_type == "top_item":
            if "top" not in selection_tree:
                selection_tree["top"] = {
                    "article_name": "",
                    "subitems": {},
                }
            selection_tree["top"]["subitems"][display_text] = new_node

        elif node_type == "heading":
            while heading_stack[-1][0] >= level:
                heading_stack.pop()

            parent_subitems = heading_stack[-1][1]
            parent_subitems[display_text] = new_node

            heading_stack.append((level, new_node["subitems"]))
            bullet_stack.clear()

        elif node_type == "bullet":
            while bullet_stack and bullet_stack[-1][0] >= level:
                bullet_stack.pop()

            if bullet_stack:
                parent_subitems = bullet_stack[-1][1]
            else:
                parent_subitems = heading_stack[-1][1]

            parent_subitems[display_text] = new_node
            bullet_stack.append((level, new_node["subitems"]))

    return selection_tree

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

def build_selection_list(_selection_tree, selection_list=None):
    if selection_list is None:
        selection_list = []

    for _, details in _selection_tree.items():
        article_name, subitems = details.values()

        if article_name:
            selection_list.append(article_name)

        if subitems:
            build_selection_list(subitems, selection_list)

    return selection_list

def display_selection_screen(_selection_tree, _selection_list, depth=0, id=[1], num_of_digits_of_max_id=None):
    if num_of_digits_of_max_id is None:
        num_of_digits_of_max_id = len(str(len(_selection_list)))
    
    for key, details in _selection_tree.items():
        article_name, subitems = details.values()
        formatted_id = f"[{id[0]:>{num_of_digits_of_max_id}}]"

        # Heading or subheading
        if not article_name:
            if depth == 0:
                print(f"=== {key} ===")
            else:
                print(f"{"  " * depth}{key}:")
        else:
            print(f"{"  " * depth}{formatted_id} {key}")
            id[0] += 1
        
        if subitems:
            display_selection_screen(subitems, _selection_list, depth+1, id, num_of_digits_of_max_id)

tree = build_selection_tree(content)
x = build_selection_list(tree)
# print(len(x))

display_selection_screen(tree, x)