import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "nepal-map.html")

with open(f"{DATA}/map_data.json", encoding="utf-8") as f:
    map_data_raw = f.read()

# defensive: avoid premature </script> termination
map_data_raw = map_data_raw.replace("</script", "<\\/script")

with open(f"{HERE}/template.html", encoding="utf-8") as f:
    template = f.read()

out = template.replace("/*__MAP_DATA__*/", map_data_raw)

with open(OUT, "w", encoding="utf-8") as f:
    f.write(out)

print("wrote", OUT, os.path.getsize(OUT) / 1024, "KB")
