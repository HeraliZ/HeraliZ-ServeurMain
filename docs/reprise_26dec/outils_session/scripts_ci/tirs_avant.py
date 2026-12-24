import json
D='/home/user/HeraliZ-ServeurMain/outils/capture/scripts/'
json.dump({"_lisez_moi":["Le même essai que ci_tirs.json, avec l'ancien jugement des balles (places devinées avec la vitesse) : à comparer avec ci_tirs.json, joué en même temps sur une autre machine."],
 "options":{"comme":"ci_tirs.json","reglages":{"heralisz_tactical-server.toml":{"places_vues":"false"},"tacz-common.toml":{"ServerHitboxOffset":"3.0"}}}},
 open(D+'ci_tirs_avant.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); open(D+'ci_tirs_avant.json','a').write('\n')
