//
//  control.js
//  RadarHub
//
//  Created by Boonleng Cheong on 7/26/2021
//

import React from "react";
import { SectionHeader } from "./section-header";
import { prettyString } from "./common";
import { SingleButton, TandemButtons } from "./button";

function Control(props) {
  const elements = props.ingest?.data.control || [];
  // console.info("Control", elements);

  // if elements[0] contains the key "section"
  if (elements.length > 0 && "section" in elements[0]) {
    // Version 2
    let panels = [];
    for (let s = 0; s < elements.length; s++) {
      let section = elements[s];
      panels.push(<SectionHeader key={`h-${s}`} name={section.section} />);
      let controls = [];
      for (let k = 0; k < section.items.length; k++) {
        let item = section.items[k];
        if (typeof item !== "object" || !("Label" in item)) {
          continue;
        }
        if ("Command" in item) {
          controls.push(
            <SingleButton
              key={`${s}-${k}`}
              onClick={() => {
                props.ingest.execute(item.Command);
              }}
            >
              {prettyString(item.Label)}
            </SingleButton>
          );
        } else if ("Left" in item && "Right" in item) {
          controls.push(
            <TandemButtons
              key={`${s}-${k}`}
              onClickLeft={() => {
                props.ingest.execute(item.Left);
              }}
              onClickRight={() => {
                props.ingest.execute(item.Right);
              }}
            >
              {prettyString(item.Label)}
            </TandemButtons>
          );
        }
      }
      panels.push(<div key={`c-${s}`} className="controlContainer">{controls}</div>);
    }
    return <div>{panels}</div>
  } else {
    // Version 1
    let controls = [];
    for (let k = 0; k < elements.length; k++) {
      let item = elements[k];
      if (typeof item !== "object" || !("Label" in item)) {
        continue;
      }
      if ("Command" in item) {
        controls.push(
          <SingleButton
            key={k}
            onClick={() => {
              props.ingest.execute(item.Command);
            }}
          >
            {prettyString(item.Label)}
          </SingleButton>
        );
      } else if ("Left" in item && "Right" in item) {
        controls.push(
          <TandemButtons
            key={k}
            onClickLeft={() => {
              props.ingest.execute(item.Left);
            }}
            onClickRight={() => {
              props.ingest.execute(item.Right);
            }}
          >
            {prettyString(item.Label)}
          </TandemButtons>
        );
      }
    }
    return (
      <div>
        <SectionHeader name="control" />
        <div className="controlContainer">{controls}</div>
      </div>
    );
  }
}

export { Control };
