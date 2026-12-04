//
//  live.js
//  RadarHub
//
//  This is a model
//
//  Created by Boonleng Cheong on 7/25/2021.
//

import { Ingest } from "./ingest";
import { FIFOBuffer } from "./fifo";

const nameStyle = "background-color: seagreen; color: white; padding: 2px 4px; border-radius: 3px; margin: -2px 0";

class Live extends Ingest {
  constructor(pathway, label = "") {
    super(pathway, label);

    this.state = {
      ...this.state,
      liveUpdate: false,
      sweepMode: false,
    };
    this.data = {
      ...this.data,
      t: null,
      ch1: {
        i: [],
        q: [],
        a: [],
      },
      ch2: {
        i: [],
        q: [],
        a: [],
      },
      health: { time: 0 },
      control: { time: 0 },
      ray: new FIFOBuffer(),
      ray2: new FIFOBuffer(),
    };

    this.connect = this.connect.bind(this);
    this.execute = this.execute.bind(this);
    this.disconnect = this.disconnect.bind(this);

    this.worker = new Worker(new URL("./live.worker.js", import.meta.url));
    this.worker.onmessage = this.handleMessage;
    this.init();
  }

  handleMessage({ data: { type, state, payload } }) {
    if (type == "message") {
      this.state = {
        ...this.state,
        ...state,
      };
      this.showMessage(payload);
      console.log(this.state);
    } else if (type == "response") {
      this.showResponse(payload, 2500);
    } else if (type == "health") {
      this.data.health = payload;
    } else if (type == "control") {
      this.data.control = payload;
      console.log("Live.handleMessage control", this.data.control);
    } else if (type == "scope") {
      //if (this.state.tic < 5) console.log(payload);
      this.data.ch1 = payload.ch1;
      this.data.ch2 = payload.ch2;
      if (this.data.t === null || this.data.t.length != payload.count) {
        this.data.t = new Float32Array(Array(payload.count).keys());
      }
    } else if (type == "ray") {
      if (payload.accumulate) {
        this.data.ray.holdData();
        this.data.ray2.holdData();
      } else {
        this.data.ray.releaseData();
        this.data.ray2.releaseData();
      }
      this.data.ray.enqueue(payload);
      this.data.ray2.enqueue(payload);
    } else if (type == "action") {
      if (payload == "cls") {
        this.clearView();
        console.log(`%clive.handleMessage() action: cls`, nameStyle, "");
      }
    }
    this.onUpdate(this.state.tic++);
  }

  //

  init() {
    if (this.state.verbose) {
      console.info(`%clive.init()%c   pathway = ${this.pathway}`, nameStyle, "");
    }
    this.worker.postMessage({ task: "init", name: this.pathway });
    // this.worker.postMessage({ task: "init" });
  }

  connect() {
    this.message = "Connecting ...";
    this.onUpdate(this.state.tic++);
    const p = window.location.protocol == "https:" ? "wss" : "ws";
    const url = `${p}://${window.location.host}/ws/${this.pathway}/`;
    console.log(`%clive.connect()%c Connecting ${this.pathway}`, nameStyle, "");
    this.worker.postMessage({
      task: "connect",
      payload: {
        url: url,
        pathway: this.pathway,
      },
    });
  }

  execute(command) {
    this.worker.postMessage({
      task: "execute",
      payload: command,
    });
  }

  disconnect() {
    this.worker.postMessage({
      task: "disconnect",
    });
  }

  disableLiveUpdate() {
    // this.worker.postMessage({ task: "toggle", name: "offline" });
    console.log(`%clive.disableLiveUpdate()%c`, nameStyle, "");
  }

  enableLiveUpdate() {
    // this.worker.postMessage({ task: "toggle", name: "scan" });
    console.log(`%clive.enableLiveUpdate()%c`, nameStyle, "");
  }

  clearView() {
    const payload = {
      type: 0,
      flag: 0,
      rs: 0,
      rd: 0,
      tic: 0,
      toc: 0,
      count: 1,
      accumulate: false,
      clearview: true,
      showline: false,
      elevation: null,
      azimuth: null,
      tics: new Float32Array(4).fill(0),
      values: new Uint8Array(1).fill(0),
      points: new Float32Array(12).fill(0),
    };
    this.data.ray.enqueue(payload);
    this.data.ray2.enqueue(payload);
    console.log(`%clive.clearView()%c`, nameStyle, "");
  }
}

export { Live };
