import React from "react";
import "./parcel.css";

type Parcel = { id: string; recipient: string; delayed: boolean };
type Props = { parcels: Parcel[]; open: (id: string) => void };

export function ParcelBoard({ parcels, open }: Props) {
  return <section><h1>Parcel desk</h1></section>;
}
