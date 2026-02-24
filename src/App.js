import React, { useState, useEffect } from "react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";

function App() {
  const [position, setPosition] = useState([17.6868, 83.2185]); // default coords

  useEffect(() => {
    if (navigator.geolocation) {
      const watcher = navigator.geolocation.watchPosition(
        (pos) => {
          setPosition([pos.coords.latitude, pos.coords.longitude]);
        },
        (err) => {
          console.error("Geolocation error:", err);
        },
        {
          enableHighAccuracy: true, // request GPS-level accuracy
          timeout: 5000,            // wait max 5s
          maximumAge: 0             // no cached location
        }
      );

      // cleanup watcher when component unmounts
      return () => navigator.geolocation.clearWatch(watcher);
    }
  }, []);

  return (
    <div>
      <h2>🚑 Ambulance Routing System</h2>
      <MapContainer center={position} zoom={18} style={{ height: "500px", width: "100%" }}>
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        />
        <Marker position={position}>
          <Popup>Your Current Location</Popup>
        </Marker>
      </MapContainer>
    </div>
  );
}

export default App;