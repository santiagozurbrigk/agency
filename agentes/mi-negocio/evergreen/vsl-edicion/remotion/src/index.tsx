import React from "react"; import {Composition, registerRoot} from "remotion"; import {V1, META1} from "./V1"; import {V2, META2} from "./V2"; import d1 from "./datos_v1.json"; import d2 from "./datos_v2.json";
const c = {fps: 50, width: 1920, height: 1080};
registerRoot(() => <><Composition id="V1" component={V1 as any} {...c} durationInFrames={2 * Math.round(d1.dur * 25)} defaultProps={{meta: META1}} /><Composition id="V2" component={V2 as any} {...c} durationInFrames={2 * Math.round(d2.dur * 25)} defaultProps={{meta: META2}} /></>);
