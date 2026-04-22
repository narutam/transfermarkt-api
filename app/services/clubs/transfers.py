from dataclasses import dataclass
from typing import Optional

from bs4 import BeautifulSoup

from app.services.base import TransfermarktBase
from app.utils.utils import extract_from_url


@dataclass
class TransfermarktClubTransfers(TransfermarktBase):
    """
    Scrapes the club transfers page from Transfermarkt.

    URL pattern: https://www.transfermarkt.com/-/transfers/verein/{club_id}/saison_id/{season_id}
    """

    club_id: str = None
    season_id: Optional[str] = None
    URL: str = "https://www.transfermarkt.com/-/transfers/verein/{club_id}/saison_id/{season_id}"

    def __post_init__(self) -> None:
        self.URL = self.URL.format(
            club_id=self.club_id,
            season_id=self.season_id or "",
        )
        self.bsoup: BeautifulSoup = self.request_url_bsoup()
        self.page = self.convert_bsoup_to_page(self.bsoup)

    def __parse_club_name(self) -> str:
        tag = self.bsoup.find("h1", {"class": lambda c: c and "data-header__headline" in c})
        if tag:
            return tag.get_text(strip=True)
        tag = self.bsoup.find("title")
        return tag.get_text(strip=True).split(" - ")[0] if tag else ""

    def __parse_season(self) -> str:
        tag = self.bsoup.find("select", {"name": "saison_id"})
        if tag:
            opt = tag.find("option", selected=True)
            if opt:
                return opt.get_text(strip=True)
        return self.season_id or ""

    def __parse_transfers_from_box(self, box: BeautifulSoup, direction: str) -> list:
        transfers = []
        table = box.find("table", {"class": lambda c: c and "items" in c.split() if c else False})
        if not table:
            return transfers

        tbody = table.find("tbody")
        rows = tbody.find_all("tr") if tbody else table.find_all("tr")

        for row in rows:
            if "bg_class_" in row.get("class", [""])[0] if row.get("class") else False:
                continue
            cells = row.find_all("td")
            if len(cells) < 3:
                continue

            try:
                # Player name + ID from first hauptlink cell
                player_id = None
                player_name = None
                player_image = None
                img_tag = row.find("img", {"class": lambda c: c and "bilderrahmen" in c if c else False})
                if not img_tag:
                    img_tag = row.find("img", src=lambda s: s and "images/spieler" in s if s else False)
                if img_tag:
                    player_image = (img_tag.get("data-src") or img_tag.get("src") or "").split("?")[0]

                name_cell = row.find("td", {"class": lambda c: c and "hauptlink" in c.split() if c else False})
                if name_cell:
                    a_tag = name_cell.find("a")
                    if a_tag:
                        player_name = a_tag.get_text(strip=True)
                        href = a_tag.get("href", "")
                        player_id = extract_from_url(href) if href else None

                if not player_name:
                    continue

                # Position — usually in a td after the name cell
                position = None
                pos_cells = row.find_all("td", {"class": lambda c: c and "pos" in c if c else False})
                if pos_cells:
                    position = pos_cells[0].get_text(strip=True)
                else:
                    all_cells_text = [c.get_text(strip=True) for c in cells]
                    if len(all_cells_text) > 1:
                        position = all_cells_text[1] if all_cells_text[1] not in ("", "-") else None

                # Age
                age = None
                age_cells = row.find_all("td", {"class": lambda c: c and "zentriert" in c.split() if c else False})
                for ac in age_cells:
                    txt = ac.get_text(strip=True)
                    if txt.isdigit():
                        age = txt
                        break

                # Other club (from or to)
                other_club_name = None
                other_club_id = None
                other_club_image = None
                no_border_cells = row.find_all("td", {"class": lambda c: c and "no-border-links" in c if c else False})
                for nbc in no_border_cells:
                    a = nbc.find("a")
                    if a and a.get_text(strip=True):
                        other_club_name = a.get_text(strip=True)
                        href = a.get("href", "")
                        other_club_id = extract_from_url(href) if href else None
                        logo = nbc.find("img")
                        if logo:
                            other_club_image = (logo.get("data-src") or logo.get("src") or "").split("?")[0]
                        break

                # Fee — last rechts-hauptlink or rechts cell
                fee = None
                fee_cells = row.find_all("td", {"class": lambda c: c and "rechts" in c.split() if c else False})
                for fc in reversed(fee_cells):
                    a = fc.find("a")
                    txt = (a.get_text(strip=True) if a else fc.get_text(strip=True))
                    if txt and txt not in ("-", ""):
                        fee = txt
                        break

                # Market value — usually second-to-last rechts cell
                market_value = None
                if len(fee_cells) >= 2:
                    mv_cell = fee_cells[-2]
                    a = mv_cell.find("a")
                    market_value = (a.get_text(strip=True) if a else mv_cell.get_text(strip=True)) or None

                if direction == "in":
                    club_from = {"id": other_club_id, "name": other_club_name, "image": other_club_image}
                    club_to   = {"id": self.club_id, "name": None, "image": None}
                else:
                    club_from = {"id": self.club_id, "name": None, "image": None}
                    club_to   = {"id": other_club_id, "name": other_club_name, "image": other_club_image}

                transfers.append({
                    "player_id":    player_id,
                    "player_name":  player_name,
                    "player_image": player_image,
                    "position":     position,
                    "age":          age,
                    "nationality":  None,
                    "club_from":    club_from,
                    "club_to":      club_to,
                    "fee":          fee,
                    "market_value": market_value,
                    "date":         None,
                    "direction":    direction,
                })
            except Exception:
                continue

        return transfers

    def get_club_transfers(self) -> dict:
        transfers = []

        # Find all boxes — arrivals and departures are separate boxes
        boxes = self.bsoup.find_all("div", {"class": lambda c: c and "box" in c.split() if c else False})
        for box in boxes:
            header = box.find(["h2", "h3"], {"class": lambda c: c and ("content-box-headline" in c if c else False)})
            if not header:
                header = box.find("div", {"class": lambda c: c and "table-header" in c if c else False})
            if not header:
                continue

            header_text = header.get_text(strip=True).lower()
            if any(kw in header_text for kw in ("arrival", "zuzgang", "in", "signing")):
                transfers.extend(self.__parse_transfers_from_box(box, "in"))
            elif any(kw in header_text for kw in ("departure", "abgang", "out", "loan out")):
                transfers.extend(self.__parse_transfers_from_box(box, "out"))

        self.response["id"] = self.club_id
        self.response["name"] = self.__parse_club_name()
        self.response["season_id"] = self.__parse_season()
        self.response["transfers"] = transfers
        return self.response
