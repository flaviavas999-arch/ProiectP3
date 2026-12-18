
[out:json][timeout:60];

area
  ["boundary"="administrative"]
  ["name"~"^(Timișoara|Ghiroda|Dumbrăvița|Giroc|Chișoda|Șag|Moșnița Nouă|Giarmata|Săcălaz)$"]
  ->.study;

(
  nwr(area.study)["emergency"="ambulance_station"];
  nwr(area.study)["amenity"="ambulance_station"];
  nwr(area.study)["amenity"="hospital"];
  nwr(area.study)["amenity"="fire_station"];
);

out center tags;
