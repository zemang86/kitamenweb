#!/usr/bin/env python3
"""Canonical venue classification for the Malaysian grassroots esports census.

WHY THIS IS A CURATED MAP AND NOT A KEYWORD RULE
------------------------------------------------
Venue strings are hand-typed by organisers, so no regex classifies them correctly.
Every keyword rule tried against this snapshot broke in both directions:

  - "Youth Town, Amanjaya Sungai Petani"      matched /mall/ via Amanjaya  -> not a mall
  - "Perkarangan UTC Kuantan"                 matched /mall/-ish lists     -> a government UTC
  - "Dewan Wawasan, Politeknik Port Dickson"  matched /dewan/              -> the host is a campus
  - "Mahkota Parade", "The Curve", "Gurney Paragon", "Setapak Central"     -> malls with no
    mall-word in the name at all

Successive keyword lists put the mall count anywhere between 36 and 59 depending
purely on which names were in the list. That is a number invented by the rule, not
measured from the data, and the pillar already publishes one such figure (44) that
no rule reproduces. Same lesson as prize.py: an unreproducible number must not stay
load-bearing.

The physical set is only 243 distinct strings across 265 rows, so it is curated once,
by hand, here -- data in the repo, auditable line by line, exact by construction.

THE RULE
--------
Each venue gets ONE category: the HOST that lent the room. A hall inside an
institution is classified as that institution, because the story is who owns the
room, not what the room is called -- "Dewan Wawasan, Politeknik Port Dickson" is a
campus lending a hall. `dewan` therefore means a STANDALONE community hall (dewan
serbaguna / dewan orang ramai / balai raya / dewan suarah), which is the thing the
"borrowed rooms" claim is actually about.

One category each means the counts PARTITION the 265 physical events and sum
exactly. The published §5.5 table let categories overlap, which is why its rows
could not be added up.

Scope: grassroots tier, kind == "state" (265 rows). Online (95), tba (9),
nationwide (2) and unlocated (1) have no venue to classify.
"""
import collections
import csv
import os

from prize import load

# Category -> human label used in prose and charts.
LABELS = {
    "mall": "Shopping mall",
    "dewan": "Community hall (dewan)",
    "esports": "Esports hub / gaming lounge",
    "govt": "Government / civic / sports complex",
    "campus": "University / college",
    "retail": "Shop / showroom",
    "fnb": "Cafe / restaurant",
    "hotel": "Hotel / convention centre",
    "school": "School",
    "mosque": "Mosque",
    "other": "Other borrowed space",
}

# Purpose-built for competitive gaming. Everything else is a room borrowed from
# some other business -- that distinction is the article's whole thesis.
PURPOSE_BUILT = {"esports"}

VENUES = {
    # ---- shopping malls -------------------------------------------------
    "1st Avenue Mall, PULAU PINANG": "mall",
    "AEON Bukit Raja, SELANGOR": "mall",
    "AEON Mall Cheras, KUALA LUMPUR": "mall",
    "AEON Mall Ipoh Station 18, PERAK": "mall",
    "AEON Mall Taman Equine, SELANGOR": "mall",
    "AEON Rawang Anggun, SELANGOR": "mall",
    "AEON Taman Maluri Shopping Centre, KUALA LUMPUR": "mall",
    "Aeon Mall Taman Maluri, KUALA LUMPUR": "mall",
    "Aeon Taman Maluri Shopping Centre": "mall",
    "Aeon Taman Maluri Shopping Centre, KUALA LUMPUR": "mall",
    "Alor Star Mall, KEDAH": "mall",
    "Arked Mara Kayangan Square (The Store Kangar), PERLIS": "mall",
    "Bangsar Shopping Centre, KUALA LUMPUR": "mall",
    "Boulevard Mall Bintulu, SARAWAK": "mall",
    "Central i-City, SHAH ALAM": "mall",
    "Central i-City, Shah Alam, SELANGOR": "mall",
    "DPULZE Shopping Centre, CYBERJAYA": "mall",
    "East Coast Mall, Kuantan, PAHANG": "mall",
    "Evo Mall Bangi, SELANGOR": "mall",
    "Gurney Paragon, PULAU PINANG": "mall",
    "IOI City Mall, vivo Concept Store, KUALA LUMPUR": "mall",
    "IOI Mall Damansara, SELANGOR": "mall",
    "Imago Jaya Shopping Mall Petaling Jaya, SELANGOR": "mall",
    "Imago Shopping Mall, SABAH": "mall",
    "JUMPA Sungei Wang Plaza, KUALA LUMPUR": "mall",
    "JUMPA, Sungei Wang Plaza, KUALA LUMPUR": "mall",
    "KSL Esplanade Mall, Klang, KUALA LUMPUR": "mall",
    "Kangar Jaya Mall, PERLIS": "mall",
    "LG Jumpa, Sungei Wang Plaza, KUALA LUMPUR": "mall",
    "LG2, Blue Atrium, Sunway Pyramid": "mall",
    "LG2, Blue Atrium, Sunway Pyramid, SELANGOR": "mall",
    "LaLaport BBCC Exhibition Hall, Level 4, KUALA LUMPUR": "mall",
    "MYDIN Taman Batik, Sungai Petani, KEDAH": "mall",
    "Mahkota Parade, MELAKA": "mall",
    "MidValley Southkey, Johor Bahru, JOHOR": "mall",
    "MyTOWN Shopping Centre, KUALA LUMPUR": "mall",
    "Palm Square, SABAH": "mall",
    "Paradigm Mall, JOHOR": "mall",
    "Pasar Seni, KUALA LUMPUR": "mall",            # Central Market -- retail/heritage arcade
    "Pavilion Bukit Jalil, KUALA LUMPUR": "mall",
    "Plaza Merdeka Shopping Complex, Kuching, SARAWAK": "mall",
    "Quill City Mall, KUALA LUMPUR": "mall",
    "Setapak Central, Central Court, KUALA LUMPUR": "mall",
    "Sungei Wang Plaza, KUALA LUMPUR": "mall",
    "Sunway Velocity Mall": "mall",
    "Sunway Wangsa Mall, KUALA LUMPUR": "mall",
    "TGV, 1 Utama, SELANGOR": "mall",              # cinema inside 1 Utama
    "Tapak Parking Amanjaya Mall ,Sungai Petani, KEDAH": "mall",   # the mall car park
    "The Curve, Mutiara Damansara, SELANGOR": "mall",
    "The Curve, SELANGOR": "mall",
    "Wonderful, ST3 Shopping Mall, Kuching, SARAWAK": "mall",
    "ang Walk, Komtar Business Park, PULAU PINANG": "mall",

    # ---- standalone community halls -------------------------------------
    "Balairaya Felda Palong 9, Jempol, NEGERI SEMBILAN": "dewan",
    "Ballroom Dewan Jubli Perak, Sultan Abdul Aziz, SHAH ALAM": "dewan",
    "Dewan Ar-Riyadah Residence, TERENGGANU": "dewan",
    "Dewan Astaka, Batu Kurau, PERAK": "dewan",
    "Dewan Bunga Lili U10, Alam Budiman, Shah Alam, SELANGOR": "dewan",
    "Dewan Dahlia, BCIC Lodge, Kuantan, PAHANG": "dewan",
    "Dewan Kasturi, Japerun Ayer Keroh, MELAKA": "dewan",
    "Dewan MPKS Puncak Alam, SELANGOR": "dewan",
    "Dewan Maksak Likas, SABAH": "dewan",
    "Dewan Masyarakat Ranau, SABAH": "dewan",
    "Dewan Muafakat Pulai Indah & Dataran Niaga Pulai Indah, JOHOR": "dewan",
    "Dewan Muafakat Pulai Indah, JOHOR": "dewan",
    "Dewan Muhibbah, Pulau Gadong, MELAKA": "dewan",
    "Dewan Nusantara, Gelang Patah, JOHOR": "dewan",
    "Dewan Orang Ramai Batang Kali, Hulu Selangor, SELANGOR": "dewan",
    "Dewan Orang Ramai Batu Kikir, NEGERI SEMBILAN": "dewan",
    "Dewan Puncak Kasih, Bukit Layang-Layang, JOHOR": "dewan",
    "Dewan Semai Bakti FELDA Bukit Goh, PAHANG": "dewan",
    "Dewan Semai Bakti Felda Sungai Tengi, SELANGOR": "dewan",
    "Dewan Serbaguna SS7/28 MBPJ, SELANGOR": "dewan",
    "Dewan Serbaguna Spaoh, SARAWAK": "dewan",
    "Dewan Serbaguna, Taman Sukma, SARAWAK": "dewan",
    "Dewan Sri Kenyalang, UPMS": "dewan",
    "Dewan Sri Tanjong, Tanjong Malim, PERAK": "dewan",
    "Dewan Terbuka Taman Desa Kiara, Sikamat, NEGERI SEMBILAN": "dewan",
    "Dewan Tunku Ampuan Najihah, Seri Menanti, NEGERI SEMBILAN": "dewan",
    "Khemah Utama SKS Kapit, Dewan Suarah Kapit, SARAWAK": "dewan",

    # ---- purpose-built esports / gaming ---------------------------------
    "Ancient Galaxy E-sports Hub, MELAKA": "esports",
    "Ancient Galaxy Esport Hub Melaka, MELAKA": "esports",
    "Ancient Galaxy Esports Hub": "esports",
    "Ancient Galaxy Esports Hub, MELAKA": "esports",
    "Atlas Gamers Uptown Damansara, SELANGOR": "esports",
    "Atlas Gamers, Damansara Uptown, SELANGOR": "esports",
    "Best Game Esports Studio, KELANTAN": "esports",
    "Cove Circuit Bandar Sunway": "esports",              # sim-racing centre
    "Cove Circuit Cyberjaya": "esports",
    "ESI Grand Hall, ESI Hub, Spacerubix, Puchong, KUALA LUMPUR": "esports",
    "Esports Arena, MPH Centexs Kuching, SARAWAK": "esports",
    "FlashPoint X Studio, IM7, Kuantan, PAHANG": "esports",
    "GamesMY Maxim Sentul, KUALA LUMPUR": "esports",
    "Hub Esport Persatuan Sukan Elektronik LABUAN": "esports",
    "MNA Gaming Lounge, Kuantan, PAHANG": "esports",
    "Maida Esports Gaming Hub, Ujana Kewangan, LABUAN": "esports",
    "Metadise Sim Racing Centre, The Podium, SARAWAK": "esports",
    "NPC LOBBY, SELANGOR": "esports",
    "Paddock @ X Park, Sunway Seren": "esports",          # sim-racing
    "Revo Gaming JB, JOHOR": "esports",
    "Revo Gaming, Johor Bahru, JOHOR": "esports",
    "T1 Internet Cyber Cafe, Kuching, SARAWAK": "esports",
    "Terengganu Digital 1303 (TD1303), TERENGGANU": "esports",
    "The Cage, Lalaport, KUALA LUMPUR": "esports",        # esports venue sited in a mall
    "The Paddock PJ, SELANGOR": "esports",                # sim-racing
    "Todak Academy, CoPlace 11, CYBERJAYA": "esports",
    "XSpeed Lounge, Seksyen 7 Shah Alam, SELANGOR": "esports",

    # ---- government / civic / public sports ------------------------------
    "Ballroom, Stadium Hang Jebat, MELAKA": "govt",
    "Dataran Deasoka Kota Kinabalu, SABAH": "govt",
    "Dataran Lok 9, Kuala Perlis, PERLIS": "govt",
    "Dataran Merdeka, KUALA LUMPUR": "govt",
    "Dataran Musang King, Raub, PAHANG": "govt",
    "Dataran Muzium Negara, KUALA LUMPUR": "govt",
    "Dataran Putrajaya, PUTRAJAYA": "govt",
    "Dataran Starwalk, Alor Setar, KEDAH": "govt",
    "Dataran Temerloh, PAHANG": "govt",
    "Dataran Tun Sri Lanang, Kota Tinggi, JOHOR": "govt",
    "Dewan Kompleks Jabatan Belia dan Sukan, PERLIS": "govt",
    "Dewan Serbaguna Jabatan Wilayah Persekutuan": "govt",
    "Dewan Serbaguna Menara Seri Wilayah, Jabatan Wilayah Persekutuan, PUTRAJAYA": "govt",
    "Dewan Serbaguna, Kompleks Sukan W.P. Labuan, LABUAN": "govt",
    "Gelanggang Berbumbung, Kompleks Sukan Kota Kinabalu, SABAH": "govt",
    "Japerun DUN Kesidang, MELAKA": "govt",
    "Kompleks Arena Dataran Tampin": "govt",
    "Kompleks Belia dan Sukan Negeri Pahang (KOMBES), PAHANG": "govt",
    "Kompleks Sukan Komuniti, SPG Pertang, NEGERI SEMBILAN": "govt",
    "Kompleks Sukan Laut Antarabangsan, WP LABUAN": "govt",
    "NADI Taman Angkasa Nuri, MELAKA": "govt",
    "Padang Awam Taman Keladi, Sungai Petani, KEDAH": "govt",
    "Padang Lasar Bintulu, SARAWAK": "govt",
    "Pejabat Daerah dan Tanah Kinta, Ipoh, PERAK": "govt",
    "Perbadanan Putrajaya, PUTRAJAYA": "govt",
    "Perkarangan Kompleks Sukan Likas, Kota Kinabalu, SABAH": "govt",
    "Perkarangan Pusat Khidmat Rakyat Parlimen Nibong Tebal, PULAU PINANG": "govt",
    "Perkarangan Stadium Darul Aman,Alor Setar, KEDAH": "govt",
    "Perkarangan UTC Kuantan, PAHANG": "govt",
    "Perpustakaan Awam Kangar, PERLIS": "govt",
    "Pusat Sebaran Maklumat Nasional (NADI) Chenderiang, PERAK": "govt",
    "Renggam Stadium, JOHOR": "govt",
    "Stadium Juara, Bukit Kiara, KUALA LUMPUR": "govt",
    "Stadium Tun Abdul Razak, PAHANG": "govt",
    "Tapak Pasar Tani Putrajaya Presint 4, PUTRAJAYA": "govt",

    # ---- universities / colleges ----------------------------------------
    "Arena TAR UMT, KUALA LUMPUR": "campus",
    "Asia Pacific University (APU), KUALA LUMPUR": "campus",
    "Asia Pacific University, Building C Auditorium 3, KUALA LUMPUR": "campus",
    "Auditorium Kompleks Perdanasiswa, Universiti Malaya, KUALA LUMPUR": "campus",
    "CENTEXS Lundu, SARAWAK": "campus",
    "Centre for Technology Excellence Sarawak (CENTEXS), SARAWAK": "campus",
    "Chancellor Hall, University of Technology Sarawak (SIBU), SARAWAK": "campus",
    "Curtin University Malaysia, SARAWAK": "campus",
    "DPS 2, KOMCA, Universiti Sains Malaysia": "campus",
    "Dewan Sti Balau, UiTM Mukah, SARAWAK": "campus",
    "Dewan Wawasan, Politeknik Port Dickson, NEGERI SEMBILAN": "campus",
    "E4 & E5, KPTM Bangi, SELANGOR": "campus",
    "FBE, UNIMAS, SARAWAK": "campus",
    "IBS College Campus, SARAWAK": "campus",
    "IPDAS Kampus Keningau": "campus",
    "IRC, UNITEN": "campus",
    "Kolej Laila Taib, SARAWAK": "campus",
    "MMU Cyberjaya Campus FCM atrium": "campus",
    "NE-1-10, Sunway College, SELANGOR": "campus",
    "Perpustakaan Tuanku Bainun, Kampus Sultan Abdul Jalil Shah UPSI": "campus",
    "Perpustakaan Tun Abdul Razak (PTAR) UiTM Kampus Kuala Pilah, N9": "campus",
    "Politeknik Tuanku Syed Sirajuddin, Arau, PERLIS": "campus",
    "SEGi College Sarawak, SARAWAK": "campus",
    "Sunway University, SELANGOR": "campus",
    "Tapak Pesta KAB, UPSI": "campus",
    "UiTM Cawangan Pulau Pinang": "campus",
    "UniKL MIDI, KUALA LUMPUR": "campus",
    "Universiti Malaya, KUALA LUMPUR": "campus",

    # ---- schools ---------------------------------------------------------
    "Dewan Alif, Kolej Tingkatan 6 Astana, PAHANG": "school",
    "Dewan Low Tien Sang, SJK(C) Selayang Baru, SELANGOR": "school",
    "Dewan Maahad Tahfiz Al-Istiqamah (MTIS), Temerloh, PAHANG": "school",
    "Dewan SK Santan, Kangar, PERLIS": "school",
    "SK Jalan Raja Syed Alwi, Kangar, PERLIS": "school",
    "SK Kuala Selangor, SELANGOR": "school",
    "SMI Al-Amin Gombak, SELANGOR": "school",
    "SMK Permatang Pasir, PULAU PINANG": "school",

    # ---- shops & showrooms -----------------------------------------------
    "Cardztop, Papillion MJC, SARAWAK": "retail",
    "Family Mart Kanowit, SARAWAK": "retail",
    "Footsies Room , GM Hobby Garage, Kompleks Asia City, SABAH": "retail",
    "GM Hobby Garage KK, Kompleks Asia City, Kota Kinabalu, SABAH": "retail",
    "Hextar World Empire City, Petaling Jaya, SELANGOR": "retail",
    "Hextar World Empire City, SELANGOR": "retail",
    "Hextar World at Empire City, Petaling Jaya, SELANGOR": "retail",
    "Hextar World at Empire City, SELANGOR": "retail",
    "PROTON e.MAS - HK Electra Kuantan, PAHANG": "retail",
    "Porsche Centre Ara Damansara": "retail",
    "Porsche Centre Johor Bahru": "retail",
    "Porsche Centre Sungai Besi, KUALA LUMPUR": "retail",
    "Porsche Centre, PULAU PINANG": "retail",
    "Proton DX, KUALA LUMPUR": "retail",
    "Proton Top Zone Auto Gallery, Sungai Dua, PULAU PINANG": "retail",
    "Saikyo Hobby, KUALA LUMPUR": "retail",
    "Saikyo Hobby, Taman Midah, KUALA LUMPUR": "retail",
    "VIVO Concept Store @ Sunway Velocity, KUALA LUMPUR": "retail",
    "VIVO Concept Store, Sunway Velocity, KUALA LUMPUR": "retail",

    # ---- cafes & restaurants ---------------------------------------------
    "Dewan Kelulut Cafe, Tanjong Karang, SELANGOR": "fnb",
    "Food Court Leader Jack, Kubang Gajah, Temerloh, PAHANG": "fnb",
    "Kapit Bakery & Khemah Utama Sarawakku Sayang, SARAWAK": "fnb",
    "Kelulut Cafe, Tanjong Karang, SELANGOR": "fnb",
    "Outreach Coffee, KUALA LUMPUR": "fnb",
    "Pendekar Burger, Pier 99, Bintulu, SARAWAK": "fnb",
    "Segamat Downtown Restaurant, JOHOR": "fnb",
    "Sembang @ Jalan Sultan Ismail, KUALA LUMPUR": "fnb",
    "Suasana Market Hall, SELANGOR": "fnb",
    "Suasana Market Hall, Shah Alam, SELANGOR": "fnb",

    # ---- hotels, ballrooms, convention centres, clubs ---------------------
    "Aster Hotel, Bukit Jalil, KUALA LUMPUR": "hotel",
    "D’Tempat Country Club, Sendayan, NEGERI SEMBILAN": "hotel",
    "Grand Camelia Ballroom, Tingkat 7,  Paya Bunga Hotel, TERENGGANU": "hotel",
    "Hatten Hotel Melaka, MELAKA": "hotel",
    "MIECC, Seri Kembangan, SELANGOR": "hotel",
    "Mines Beach Resort Hotel & Wellness": "hotel",
    "PICCA Convention Centre, Butterworth Arena, PULAU PINANG": "hotel",
    "Penang Waterfront Convention Centre (PWCC), PULAU PINANG": "hotel",
    "Perkarangan Hotel Paya Bunga, TERENGGANU": "hotel",

    # ---- mosques ----------------------------------------------------------
    "Dewan Masjid Baru Daerah Tatau, SARAWAK": "mosque",
    "Masjid Kampung Batu, Rembau, NEGERI SEMBILAN": "mosque",
    "Masjid Qaryah Paroi Jaya, Seremban, NEGERI SEMBILAN": "mosque",

    # ---- everything else: offices, parks, beaches, open ground ------------
    "Benteng Peserai, Batu Pahat, JOHOR": "other",
    "Bulatan Sultan Azlan Shah, Persiaran Meru, Ipoh, PERAK": "other",
    "DSBC Sg Labu, W.P. LABUAN": "other",
    "Exchange 106, Menara TRX, KUALA LUMPUR": "other",
    "Felda Sungai Tengi, Kuala Kubu Baru, SELANGOR": "other",
    "Iskandar Puteri, Johor, Kota Iskandar": "other",
    "Kuantan 188, PAHANG": "other",
    "Lanai Santai, Spacerubix, Puchong": "other",
    "Medan Niaga Kampung Melayu, Johor Bahru, JOHOR": "other",
    "Meta Data Cherating, Kuantan, PAHANG": "other",
    "Morten Walk, MELAKA": "other",
    "One Pickle Club Simpang Kuala, Alor Setar, KEDAH": "other",
    "PETRONAS Sepang International Circuit": "other",     # the real racetrack, for sim racing
    "Pantai Batu 1 Port Dickson": "other",                # a beach
    "Ruang Legar Mersing Harbour Centre, JOHOR": "other",
    "Rumah Tangsi, KUALA LUMPUR": "other",
    "Sabak Bernam, SELANGOR": "other",
    "Santai Camp, Johor Bahru, JOHOR": "other",
    "Sg Buloh, TTDI, Wangsa Maju, Puchong, Sri Gombak, Subang Jaya, , Seri Kembangan": "other",
    "Singai, Bau, SARAWAK": "other",
    "TMKE Sport Arena, Klang, SELANGOR": "other",
    "TMYIC Iskandar Puteri, JOHOR": "other",
    "Taman Harmoni Sibu, SARAWAK": "other",
    "Taman Ujana Rimba Tropika, Kota Kinabalu, SABAH": "other",
    "Youth Town, Amanjaya Sungai Petani": "other",
}


def physical(rows=None):
    """The 265 grassroots events that happen in an actual room."""
    return [r for r in (rows or load())
            if r["tier"] == "grassroots" and r["kind"] == "state"]


def categorise(rows=None):
    """[(row, category)] for every physical event. Raises on an unmapped venue."""
    out = []
    for r in physical(rows):
        v = r["venue"].strip()
        if v not in VENUES:
            raise KeyError(f"venue not classified, add it to VENUES: {v!r}")
        out.append((r, VENUES[v]))
    return out


def counts(rows=None):
    return collections.Counter(c for _r, c in categorise(rows))


if __name__ == "__main__":
    rows = load()
    cat = categorise(rows)
    c = counts(rows)
    n = len(cat)
    print(f"physical grassroots events: {n}   distinct venues: {len({r['venue'].strip() for r, _ in cat})}")
    print(f"categories partition the set: {sum(c.values()) == n}")
    print()
    for k, v in c.most_common():
        print(f"  {v:3d}  {v/n*100:4.1f}%  {LABELS[k]}")
    built = sum(v for k, v in c.items() if k in PURPOSE_BUILT)
    print()
    print(f"  purpose-built for esports : {built:3d}  ({built/n*100:.0f}%)")
    print(f"  borrowed from something else: {n-built:3d}  ({(n-built)/n*100:.0f}%)")
    print(f"  malls + dewan             : {c['mall']+c['dewan']:3d}  ({(c['mall']+c['dewan'])/n*100:.0f}%)")
