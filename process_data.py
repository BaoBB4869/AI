import json
import csv
from io import StringIO

# Dữ liệu CSV của Berlin U-Bahn stations
stations_data = """station,lng,lat
Adenauerplatz,13.30722222,52.49972222
Afrikanische Straße,13.33463333,52.56002778
Alexanderplatz,13.41194444,52.52138889
Alt-Mariendorf,13.3877,52.4391
Alt-Tegel,13.28389,52.58944
Alt-Tempelhof,13.38589722,52.46595278
Altstadt Spandau,13.20638889,52.53888889
Amrumer Straße,13.35027778,52.5425
Augsburger Straße,13.343056,52.499444
Bayerischer Platz,13.34027778,52.48833333
Berliner Straße,13.33083333,52.48722222
Bernauer Straße,13.39666667,52.5375
Biesdorf-Süd,13.5465,52.4997
Birkenstraße,13.34138889,52.53222222
Bismarckstraße,13.305,52.51138889
Blaschkoallee,13.44944444,52.45194444
Blissestraße,13.32194444,52.48666667
Boddinstraße,13.42527778,52.48
Borsigwerke,13.2907,52.5819
Brandenburger Tor,13.3777,52.5163
Breitenbachplatz,13.30805556,52.46638889
Britz-Süd,13.44805556,52.43777778
Bülowstraße,13.36341944,52.49755278
Bundesplatz,13.32851944,52.47808056
Bundestag,13.37300556,52.52001389
Cottbusser Platz,13.5964,52.5339
Dahlem-Dorf,13.28944444,52.45694444
Deutsche Oper,13.31055556,52.51194444
Eberswalder Straße,13.41222222,52.54166667
Eisenacher Straße,13.35027778,52.48944444
Elsterwerdaer Platz,13.56056,52.505
Ernst-Reuter-Platz,13.32222222,52.51194444
Fehrbelliner Platz,13.31444444,52.49027778
Frankfurter Allee,13.47472222,52.51416667
Frankfurter Tor,13.45416667,52.51583333
Franz-Neumann-Platz,13.3769,52.5667
Französische Straße,13.38916667,52.51472222
Friedrich-Wilhelm-Platz,13.3255939,52.4713689
Friedrichsfelde,13.51277778,52.50611111
Friedrichstraße,13.3864,52.5203
Gesundbrunnen,13.38944444,52.54861111
Gleisdreieck,13.37527778,52.49833333
Gneisenaustraße,13.39555556,52.49138889
Görlitzer Bahnhof,13.428,52.4992
Grenzallee,13.44388889,52.46333333
Güntzelstraße,13.33083,52.49194
Halemweg,13.28638889,52.53666667
Hallesches Tor,13.39111111,52.49777778
Hansaplatz,13.34222222,52.51777778
Haselhorst,13.23277778,52.53888889
Hauptbahnhof,13.369444,52.525278
Hausvogteiplatz,13.39666667,52.51305556
Heidelberger Platz,13.31192778,52.47998611
Heinrich-Heine-Straße,13.41638889,52.51083333
Hellersdorf,13.60639,52.53667
Hermannplatz,13.42444444,52.48638889
Hermannstraße,13.431,52.467
Hohenzollernplatz,13.325,52.49388889
Holzhauser Straße,13.29611111,52.57583333
Hönow,13.6339,52.5383
Innsbrucker Platz,13.3439,52.4786
Jakob-Kaiser-Platz,13.29361111,52.53444444
Jannowitzbrücke,13.418185,52.515656
Johannisthaler Chaussee,13.45333333,52.42916667
Jungfernheide,13.30014167,52.53096389
Kaiserdamm,13.2822,52.51
Kaiserin-Augusta-Straße,13.38457778,52.46015278
Karl-Bonhoeffer-Nervenklinik,13.329,52.578
Karl-Marx-Straße,13.43916667,52.47611111
Kaulsdorf-Nord,13.589,52.521
Kleistpark,13.36027778,52.49055556
Klosterstraße,13.41222222,52.51611111
Kochstraße/Checkpoint Charlie,13.3907,52.5075
Konstanzer Straße,13.30972222,52.49416667
Kottbusser Tor,13.41805556,52.49916667
Krumme Lanke,13.24138889,52.44333333
Kurfürstendamm,13.33277778,52.50416667
Kurfürstenstraße,13.36194444,52.5
Kurt-Schumacher-Platz,13.32657222,52.56355556
Leinestraße,13.42833333,52.47277778
Leopoldplatz,13.3591,52.5465
Lichtenberg,13.4964,52.5106
Lindauer Allee,13.3392,52.5753
Lipschitzallee,13.46277778,52.42472222
Louis-Lewin-Straße,13.61833,52.53889
Magdalenenstraße,13.48638889,52.5125
Märkisches Museum,13.40888889,52.51194444
Mehringdamm,13.38833333,52.49388889
Mendelssohn-Bartholdy-Park,13.375,52.50389
Mierendorffplatz,13.305,52.52638889
Möckernbrücke,13.38277778,52.49916667
Mohrenstraße,13.38472,52.51167
Moritzplatz,13.410833,52.503889
Museumsinsel,13.3992,52.519
Naturkundemuseum,13.3825,52.53111111
Nauener Platz,13.366389,52.550556
Neu-Westend,13.26111111,52.51555556
Neue Grottkauer Straße,13.58766432,52.52383124
Neukölln,13.44166667,52.46916667
Nollendorfplatz,13.35388889,52.49916667
Olympia-Stadion,13.25,52.51722222
Onkel Toms Hütte,13.25333333,52.45027778
Oranienburger Tor,13.38747778,52.52488611
Oskar-Helene-Heim,13.26972222,52.45027778
Osloer Straße,13.37361,52.55694
Otisstraße,13.30277778,52.57111111
Pankow,13.4122,52.567
Pankstraße,13.38167,52.55222
Paracelsus-Bad,13.34916667,52.57416667
Paradestraße,13.38611111,52.47805556
Parchimer Allee,13.44944444,52.44472222
Paulsternstraße,13.24777778,52.53805556
Platz der Luftbrücke,13.38583333,52.48555556
Podbielskiallee,13.29638889,52.46444444
Potsdamer Platz,13.3758,52.5094
Prinzenstraße,13.40611111,52.49833333
Rathaus Neukölln,13.43416667,52.48166667
Rathaus Reinickendorf,13.3257,52.5882
Rathaus Schöneberg,13.34193056,52.48311667
Rathaus Spandau,13.20027778,52.535
Rathaus Steglitz,13.3216,52.4562
Rehberge,13.3412,52.5567
Reinickendorfer Straße,13.37037778,52.53991111
Residenzstraße,13.36055556,52.57111111
Richard-Wagner-Platz,13.30638889,52.5175
Rohrdamm,13.2625,52.53722222
Rosa-Luxemburg-Platz,13.41027778,52.52833333
Rosenthaler Platz,13.40111111,52.53
Rotes Rathaus,13.4083,52.5186
Rüdesheimer Platz,13.3144059,52.4733707
Rudow,13.49611111,52.41583333
Ruhleben,13.24138889,52.52555556
Samariterstraße,13.46444444,52.51472222
Scharnweberstraße,13.31277778,52.56694444
Schillingstraße,13.42166667,52.52027778
Schlesisches Tor,13.44166667,52.50083333
Schloßstraße,13.32444,52.46083
Schönhauser Allee,13.4145,52.548
Schönleinstraße,13.42194444,52.49305556
Schwartzkopffstraße,13.37722222,52.53527778
Seestraße,13.35194,52.55056
Senefelderplatz,13.4125,52.5325
Siemensdamm,13.27305556,52.53666667
Sophie-Charlotte-Platz,13.29666667,52.51083333
Spichernstraße,13.33055556,52.49638889
Spittelmarkt,13.40361111,52.51111111
Stadtmitte,13.3894,52.5122
Strausberger Platz,13.43083333,52.51805556
Südstern,13.40777778,52.48944444
Tempelhof,13.3854,52.4708
Theodor-Heuss-Platz,13.27305556,52.50972222
Thielplatz,13.2904,52.4541
Tierpark,13.5233,52.4964
Turmstraße,13.34135278,52.52585
Uhlandstraße,13.32555556,52.5025
Ullsteinstraße,13.38430278,52.453775
Unter den Linden,13.3893,52.5169
Viktoria-Luise-Platz,13.34270278,52.49616111
Vinetastraße,13.41333333,52.55916667
Voltastraße,13.3925,52.54277778
Walter-Schreiber-Platz,13.3258186,52.4650796
Warschauer Straße,13.44904722,52.50508333
Weberwiese,13.44499167,52.51679444
Wedding,13.3661,52.5425
Weinmeisterstraße,13.40388889,52.52583333
Westhafen,13.344,52.536
Westphalweg,13.386,52.446
Wilmersdorfer Straße,13.30666667,52.50666667
Wittenau,13.334715,52.595606
Wittenbergplatz,13.34305556,52.50194444
Wuhletal,13.5771,52.5136
Wutzkyallee,13.475,52.42333333
Yorckstraße,13.36972222,52.49305556
Zitadelle,13.21777778,52.53777778
Zoologischer Garten,13.3321,52.5075
Zwickauer Damm,13.48388889,52.42333333"""

# Dữ liệu kết nối giữa các ga
connections_data = """station1,line,station2
Uhlandstraße,U1,Kurfürstendamm
Kurfürstendamm,U1,Wittenbergplatz
Wittenbergplatz,U1,Nollendorfplatz
Nollendorfplatz,U1,Kurfürstenstraße
Kurfürstenstraße,U1,Gleisdreieck
Gleisdreieck,U1,Möckernbrücke
Möckernbrücke,U1,Hallesches Tor
Hallesches Tor,U1,Prinzenstraße
Prinzenstraße,U1,Kottbusser Tor
Kottbusser Tor,U1,Görlitzer Bahnhof
Görlitzer Bahnhof,U1,Schlesisches Tor
Schlesisches Tor,U1,Warschauer Straße
Pankow,U2,Vinetastraße
Vinetastraße,U2,Schönhauser Allee
Schönhauser Allee,U2,Eberswalder Straße
Eberswalder Straße,U2,Senefelderplatz
Senefelderplatz,U2,Rosa-Luxemburg-Platz
Rosa-Luxemburg-Platz,U2,Alexanderplatz
Alexanderplatz,U2,Klosterstraße
Klosterstraße,U2,Märkisches Museum
Märkisches Museum,U2,Spittelmarkt
Spittelmarkt,U2,Hausvogteiplatz
Hausvogteiplatz,U2,Stadtmitte
Stadtmitte,U2,Mohrenstraße
Mohrenstraße,U2,Potsdamer Platz
Potsdamer Platz,U2,Mendelssohn-Bartholdy-Park
Mendelssohn-Bartholdy-Park,U2,Gleisdreieck
Gleisdreieck,U2,Bülowstraße
Bülowstraße,U2,Nollendorfplatz
Nollendorfplatz,U2,Wittenbergplatz
Wittenbergplatz,U2,Zoologischer Garten
Zoologischer Garten,U2,Ernst-Reuter-Platz
Ernst-Reuter-Platz,U2,Deutsche Oper
Deutsche Oper,U2,Bismarckstraße
Bismarckstraße,U2,Sophie-Charlotte-Platz
Sophie-Charlotte-Platz,U2,Kaiserdamm
Kaiserdamm,U2,Theodor-Heuss-Platz
Theodor-Heuss-Platz,U2,Neu-Westend
Neu-Westend,U2,Olympia-Stadion
Olympia-Stadion,U2,Ruhleben
Warschauer Straße,U3,Schlesisches Tor
Schlesisches Tor,U3,Görlitzer Bahnhof
Görlitzer Bahnhof,U3,Kottbusser Tor
Kottbusser Tor,U3,Prinzenstraße
Prinzenstraße,U3,Hallesches Tor
Hallesches Tor,U3,Möckernbrücke
Möckernbrücke,U3,Gleisdreieck
Gleisdreieck,U3,Kurfürstenstraße
Kurfürstenstraße,U3,Nollendorfplatz
Nollendorfplatz,U3,Wittenbergplatz
Wittenbergplatz,U3,Augsburger Straße
Augsburger Straße,U3,Spichernstraße
Spichernstraße,U3,Hohenzollernplatz
Hohenzollernplatz,U3,Fehrbelliner Platz
Fehrbelliner Platz,U3,Heidelberger Platz
Heidelberger Platz,U3,Rüdesheimer Platz
Rüdesheimer Platz,U3,Breitenbachplatz
Breitenbachplatz,U3,Podbielskiallee
Podbielskiallee,U3,Dahlem-Dorf
Dahlem-Dorf,U3,Thielplatz
Thielplatz,U3,Oskar-Helene-Heim
Oskar-Helene-Heim,U3,Onkel Toms Hütte
Onkel Toms Hütte,U3,Krumme Lanke
Nollendorfplatz,U4,Viktoria-Luise-Platz
Viktoria-Luise-Platz,U4,Bayerischer Platz
Bayerischer Platz,U4,Rathaus Schöneberg
Rathaus Schöneberg,U4,Innsbrucker Platz
Nollendorfplatz,U5,Kurfürstenstraße
Kurfürstenstraße,U5,Gleisdreieck
Gleisdreieck,U5,Hauptbahnhof
Hauptbahnhof,U5,Bundestag
Bundestag,U5,Brandenburger Tor
Brandenburger Tor,U5,Unter den Linden
Unter den Linden,U5,Museumsinsel
Museumsinsel,U5,Rotes Rathaus
Rotes Rathaus,U5,Alexanderplatz
Alexanderplatz,U5,Schillingstraße
Schillingstraße,U5,Strausberger Platz
Strausberger Platz,U5,Weberwiese
Weberwiese,U5,Frankfurter Tor
Frankfurter Tor,U5,Samariterstraße
Samariterstraße,U5,Frankfurter Allee
Frankfurter Allee,U5,Magdalenenstraße
Magdalenenstraße,U5,Lichtenberg
Lichtenberg,U5,Friedrichsfelde
Friedrichsfelde,U5,Tierpark
Tierpark,U5,Biesdorf-Süd
Biesdorf-Süd,U5,Elsterwerdaer Platz
Elsterwerdaer Platz,U5,Wuhletal
Wuhletal,U5,Kaulsdorf-Nord
Kaulsdorf-Nord,U5,Neue Grottkauer Straße
Neue Grottkauer Straße,U5,Cottbusser Platz
Cottbusser Platz,U5,Hellersdorf
Hellersdorf,U5,Louis-Lewin-Straße
Louis-Lewin-Straße,U5,Hönow
Alt-Tegel,U6,Borsigwerke
Borsigwerke,U6,Holzhauser Straße
Holzhauser Straße,U6,Otisstraße
Otisstraße,U6,Scharnweberstraße
Scharnweberstraße,U6,Kurt-Schumacher-Platz
Kurt-Schumacher-Platz,U6,Afrikanische Straße
Afrikanische Straße,U6,Rehberge
Rehberge,U6,Seestraße
Seestraße,U6,Leopoldplatz
Leopoldplatz,U6,Wedding
Wedding,U6,Reinickendorfer Straße
Reinickendorfer Straße,U6,Schwartzkopffstraße
Schwartzkopffstraße,U6,Naturkundemuseum
Naturkundemuseum,U6,Oranienburger Tor
Oranienburger Tor,U6,Friedrichstraße
Friedrichstraße,U6,Unter den Linden
Unter den Linden,U6,Stadtmitte
Stadtmitte,U6,Kochstraße/Checkpoint Charlie
Kochstraße/Checkpoint Charlie,U6,Hallesches Tor
Hallesches Tor,U6,Mehringdamm
Mehringdamm,U6,Platz der Luftbrücke
Platz der Luftbrücke,U6,Paradestraße
Paradestraße,U6,Tempelhof
Tempelhof,U6,Alt-Tempelhof
Alt-Tempelhof,U6,Kaiserin-Augusta-Straße
Kaiserin-Augusta-Straße,U6,Ullsteinstraße
Ullsteinstraße,U6,Westphalweg
Westphalweg,U6,Alt-Mariendorf
Rathaus Spandau,U7,Altstadt Spandau
Altstadt Spandau,U7,Zitadelle
Zitadelle,U7,Haselhorst
Haselhorst,U7,Paulsternstraße
Paulsternstraße,U7,Rohrdamm
Rohrdamm,U7,Siemensdamm
Siemensdamm,U7,Halemweg
Halemweg,U7,Jakob-Kaiser-Platz
Jakob-Kaiser-Platz,U7,Jungfernheide
Jungfernheide,U7,Mierendorffplatz
Mierendorffplatz,U7,Richard-Wagner-Platz
Richard-Wagner-Platz,U7,Bismarckstraße
Bismarckstraße,U7,Wilmersdorfer Straße
Wilmersdorfer Straße,U7,Adenauerplatz
Adenauerplatz,U7,Konstanzer Straße
Konstanzer Straße,U7,Fehrbelliner Platz
Fehrbelliner Platz,U7,Blissestraße
Blissestraße,U7,Berliner Straße
Berliner Straße,U7,Bayerischer Platz
Bayerischer Platz,U7,Eisenacher Straße
Eisenacher Straße,U7,Kleistpark
Kleistpark,U7,Yorckstraße
Yorckstraße,U7,Möckernbrücke
Möckernbrücke,U7,Mehringdamm
Mehringdamm,U7,Gneisenaustraße
Gneisenaustraße,U7,Südstern
Südstern,U7,Hermannplatz
Hermannplatz,U7,Rathaus Neukölln
Rathaus Neukölln,U7,Karl-Marx-Straße
Karl-Marx-Straße,U7,Neukölln
Neukölln,U7,Grenzallee
Grenzallee,U7,Blaschkoallee
Blaschkoallee,U7,Parchimer Allee
Parchimer Allee,U7,Britz-Süd
Britz-Süd,U7,Johannisthaler Chaussee
Johannisthaler Chaussee,U7,Lipschitzallee
Lipschitzallee,U7,Wutzkyallee
Wutzkyallee,U7,Zwickauer Damm
Zwickauer Damm,U7,Rudow
Wittenau,U8,Rathaus Reinickendorf
Rathaus Reinickendorf,U8,Karl-Bonhoeffer-Nervenklinik
Karl-Bonhoeffer-Nervenklinik,U8,Lindauer Allee
Lindauer Allee,U8,Paracelsus-Bad
Paracelsus-Bad,U8,Residenzstraße
Residenzstraße,U8,Franz-Neumann-Platz
Franz-Neumann-Platz,U8,Osloer Straße
Osloer Straße,U8,Pankstraße
Pankstraße,U8,Gesundbrunnen
Gesundbrunnen,U8,Voltastraße
Voltastraße,U8,Bernauer Straße
Bernauer Straße,U8,Rosenthaler Platz
Rosenthaler Platz,U8,Weinmeisterstraße
Weinmeisterstraße,U8,Alexanderplatz
Alexanderplatz,U8,Jannowitzbrücke
Jannowitzbrücke,U8,Heinrich-Heine-Straße
Heinrich-Heine-Straße,U8,Moritzplatz
Moritzplatz,U8,Kottbusser Tor
Kottbusser Tor,U8,Schönleinstraße
Schönleinstraße,U8,Hermannplatz
Hermannplatz,U8,Boddinstraße
Boddinstraße,U8,Leinestraße
Leinestraße,U8,Hermannstraße
Rathaus Steglitz,U9,Schloßstraße
Schloßstraße,U9,Walter-Schreiber-Platz
Walter-Schreiber-Platz,U9,Friedrich-Wilhelm-Platz
Friedrich-Wilhelm-Platz,U9,Bundesplatz
Bundesplatz,U9,Berliner Straße
Berliner Straße,U9,Güntzelstraße
Güntzelstraße,U9,Spichernstraße
Spichernstraße,U9,Kurfürstendamm
Kurfürstendamm,U9,Zoologischer Garten
Zoologischer Garten,U9,Hansaplatz
Hansaplatz,U9,Turmstraße
Turmstraße,U9,Birkenstraße
Birkenstraße,U9,Westhafen
Westhafen,U9,Amrumer Straße
Amrumer Straße,U9,Leopoldplatz
Leopoldplatz,U9,Nauener Platz
Nauener Platz,U9,Osloer Straße"""

# Xử lý stations
stations = {}
reader = csv.DictReader(StringIO(stations_data))
for row in reader:
    stations[row['station']] = {
        "lat": float(row['lat']),
        "lon": float(row['lng'])
    }

# Xử lý connections
edges = {}
reader = csv.DictReader(StringIO(connections_data))
for row in reader:
    s1, s2 = row['station1'], row['station2']
    
    if s1 not in edges:
        edges[s1] = []
    if s2 not in edges:
        edges[s2] = []
    
    if s2 not in edges[s1]:
        edges[s1].append(s2)
    if s1 not in edges[s2]:
        edges[s2].append(s1)

# Lưu files
with open('backend/data/stations.json', 'w', encoding='utf-8') as f:
    json.dump(stations, f, indent=2, ensure_ascii=False)

with open('backend/data/edges.json', 'w', encoding='utf-8') as f:
    json.dump(edges, f, indent=2, ensure_ascii=False)

print(f"✅ Đã tạo {len(stations)} ga tàu Berlin U-Bahn")
print(f"✅ Đã tạo {len(edges)} kết nối")
print(f"✅ Files đã được lưu vào backend/data/")
