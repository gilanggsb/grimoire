import React from "react";

type Props = { onLookup: (value: string) => void };

export function LookupForm({ onLookup }: Props) {
  return <form><button type="submit">Find parcel</button></form>;
}
