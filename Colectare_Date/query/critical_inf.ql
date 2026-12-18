
[out:json][timeout:180];

// Study area: administrative boundaries
area["name"~"^(Timișoara|Ghiroda|Dumbrăvița|Giroc|Chișoda|Șag|Moșnița Nouă|Giarmata|Săcălaz|Utvin)$"]
    ["boundary"="administrative"]->.studyAreas;

// Collect critical infrastructure
(
    // Education
    nwr["amenity"~"^(school|kindergarten|university)$"](area.studyAreas);

    // Healthcare
    nwr["amenity"~"^(clinic|doctors)$"](area.studyAreas);

    // Energy
    nwr["power"~"^(substation|plant|generator)$"](area.studyAreas);

    // Water and wastewater
    nwr["man_made"~"^(water_works|wastewater_plant)$"](area.studyAreas);

    // Public administration
    nwr["amenity"="townhall"](area.studyAreas);

    // Communications
    nwr["man_made"="mast"](area.studyAreas);

    // Shopping malls
    nwr["shop"="mall"](area.studyAreas);
);

out body geom;
