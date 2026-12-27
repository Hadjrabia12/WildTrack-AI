from app import create_app, db
from app.models import Station

app = create_app()

with app.app_context():
    db.create_all()

    station = db.session.get(Station, 1)

    if station is None:
        station = Station(
            id=1,
            name="WildTrack_Station_01"
        )
        db.session.add(station)
        db.session.commit()
        print("Station 1 creee.")

    print("Base de donnees initialisee avec succes.")
