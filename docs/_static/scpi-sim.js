// A simulated single-output DC power supply that speaks SCPI, for the console on the SCPI cheat
// sheet. It follows the SCPI-99 rules the page describes: each keyword matches in its short or
// long form only, a keyword in brackets can be left out, and after a semicolon a command starts
// at the level of the one before it. The output drives a fixed resistor, so the readings follow
// from the voltage setting and the current limit.

const LIMITS = { voltage: 30, current: 5 };
const LOAD_OHMS = 10;
const QUEUE_LENGTH = 10;

const MESSAGES = {
  "-108": "Parameter not allowed",
  "-109": "Missing parameter",
  "-113": "Undefined header",
  "-131": "Invalid suffix",
  "-141": "Invalid character data",
  "-222": "Data out of range",
  "-350": "Queue overflow",
};

// Standard event status register bits
const OPC = 1, EXECUTION_ERROR = 16, COMMAND_ERROR = 32, POWER_ON = 128;

class ScpiError extends Error {
  constructor(code) {
    super(MESSAGES[code]);
    this.code = code;
  }
}

/** The short form of a keyword written in SCPI's mixed case: `VOLTage` gives `VOLT`. */
export const shortForm = (keyword) => keyword.replace(/[a-z]+/g, "");

const matches = (keyword, token) => token === shortForm(keyword) || token === keyword.toUpperCase();

// `[NAME]` marks a keyword that can be left out.
function node(spec, ...rest) {
  const optional = spec.startsWith("[");
  const made = { name: optional ? spec.slice(1, -1) : spec, optional, children: [] };
  for (const item of rest) {
    if (Array.isArray(item)) made.children = item;
    else made.leaf = item;
  }
  return made;
}

const endsHere = (item) => Boolean(item.leaf) || item.children.some((child) => child.optional && endsHere(child));
const leafOf = (item) => item.leaf ?? item.children.filter((child) => child.optional).map(leafOf).find(Boolean);

function find(nodes, tokens) {
  for (const item of nodes) {
    if (matches(item.name, tokens[0])) {
      if (tokens.length === 1) {
        if (endsHere(item)) return leafOf(item);
      } else {
        const found = find(item.children, tokens.slice(1));
        if (found) return found;
      }
    }
    if (item.optional) {
      const found = find(item.children, tokens);
      if (found) return found;
    }
  }
  return null;
}

function numeric(text, { min, max, unit }) {
  const word = text.toUpperCase();
  if (matches("MINimum", word)) return min;
  if (matches("MAXimum", word)) return max;
  const parsed = /^([+-]?(?:\d+\.?\d*|\.\d+)(?:E[+-]?\d+)?)\s*([A-Z]*)$/.exec(word);
  if (!parsed) throw new ScpiError("-141");
  if (parsed[2] && parsed[2] !== unit) throw new ScpiError("-131");
  const value = Number(parsed[1]);
  if (value < min || value > max) throw new ScpiError("-222");
  return value;
}

function boolean(text) {
  const word = text.toUpperCase();
  if (word === "ON") return true;
  if (word === "OFF") return false;
  if (!/^[+-]?(?:\d+\.?\d*|\.\d+)$/.test(word)) throw new ScpiError("-141");
  return Math.round(Number(word)) !== 0;
}

const takes = (count, parameters) => {
  if (parameters.length < count) throw new ScpiError("-109");
  if (parameters.length > count) throw new ScpiError("-108");
};

export function createSupply({ noise = () => (Math.random() - 0.5) * 0.002 } = {}) {
  const state = { voltage: 0, current: LIMITS.current, output: false, esr: POWER_ON, ese: 0, sre: 0, errors: [] };

  const reset = () => Object.assign(state, { voltage: 0, current: LIMITS.current, output: false });

  function reading() {
    if (!state.output) return { volts: 0, amps: 0, mode: "OFF" };
    const limited = state.voltage / LOAD_OHMS > state.current;
    const amps = limited ? state.current : state.voltage / LOAD_OHMS;
    return { volts: amps * LOAD_OHMS, amps, mode: limited ? "CC" : "CV" };
  }

  function statusByte() {
    let value = (state.errors.length ? 4 : 0) | (state.esr & state.ese ? 32 : 0);
    if (value & state.sre) value |= 64;
    return value;
  }

  function raise(code) {
    if (state.errors.length >= QUEUE_LENGTH) state.errors[QUEUE_LENGTH - 1] = "-350";
    else state.errors.push(code);
    state.esr |= code.startsWith("-1") ? COMMAND_ERROR : EXECUTION_ERROR;
  }

  const level = (key, unit) => ({
    set(parameters) {
      takes(1, parameters);
      state[key] = numeric(parameters[0], { min: 0, max: LIMITS[key], unit });
    },
    query(parameters) {
      if (parameters.length > 1) throw new ScpiError("-108");
      return String(parameters.length ? numeric(parameters[0], { min: 0, max: LIMITS[key], unit }) : state[key]);
    },
  });
  const register = (key) => ({
    set(parameters) {
      takes(1, parameters);
      state[key] = numeric(parameters[0], { min: 0, max: 255, unit: "" }) & 255;
    },
    query: () => String(state[key]),
  });
  const measured = (key) => ({ query: () => (reading()[key] && reading()[key] + noise()).toFixed(4) });
  const amplitude = (key, unit) => [
    node("[LEVel]", [node("[IMMediate]", [node("[AMPLitude]", level(key, unit))])]),
  ];
  const sourced = [node("VOLTage", amplitude("voltage", "V")), node("CURRent", amplitude("current", "A"))];

  const tree = [
    node("[SOURce]", sourced),
    node("OUTPut", [
      node("[STATe]", {
        set(parameters) {
          takes(1, parameters);
          state.output = boolean(parameters[0]);
        },
        query: () => (state.output ? "1" : "0"),
      }),
    ]),
    node("MEASure", [
      node("[SCALar]", [
        node("VOLTage", [node("[DC]", measured("volts"))]),
        node("CURRent", [node("[DC]", measured("amps"))]),
      ]),
    ]),
    node("SYSTem", [
      node("ERRor", [
        node("[NEXT]", {
          query() {
            const code = state.errors.shift();
            return code ? `${code},"${MESSAGES[code]}"` : '0,"No error"';
          },
        }),
      ]),
      node("VERSion", { query: () => "1999.0" }),
    ]),
  ];

  const common = {
    "*IDN": { query: () => "Nominal Learning,SIM-PSU,0,1.0" },
    "*RST": { set: reset },
    "*CLS": {
      set() {
        state.errors = [];
        state.esr = 0;
      },
    },
    "*ESR": {
      query() {
        const value = state.esr;
        state.esr = 0;
        return String(value);
      },
    },
    "*ESE": register("ese"),
    "*SRE": register("sre"),
    "*STB": { query: () => String(statusByte()) },
    "*OPC": {
      set() {
        state.esr |= OPC;
      },
      query: () => "1",
    },
    "*WAI": { set() {} },
    "*TST": { query: () => "0" },
  };

  /** Run one program message, and return its responses joined as the instrument sends them. */
  function send(message) {
    const responses = [];
    let path = [];
    for (const raw of message.split(";")) {
      let unit = raw.trim();
      if (!unit) continue;
      try {
        const [, head, tail = ""] = /^(\S+)\s*(.*)$/.exec(unit);
        const query = head.endsWith("?");
        const parameters = tail.trim() ? tail.split(",").map((part) => part.trim()) : [];
        let header = (query ? head.slice(0, -1) : head).toUpperCase();
        let leaf;
        if (header.startsWith("*")) {
          leaf = common[header];
        } else {
          const fromRoot = header.startsWith(":");
          if (fromRoot) header = header.slice(1);
          const tokens = [...(fromRoot ? [] : path), ...header.split(":")];
          leaf = find(tree, tokens);
          path = tokens.slice(0, -1);
        }
        const run = leaf && (query ? leaf.query : leaf.set);
        if (!run) throw new ScpiError("-113");
        const response = run(parameters);
        if (query) responses.push(response);
      } catch (error) {
        if (!(error instanceof ScpiError)) throw error;
        raise(error.code);
      }
    }
    return responses.join(";");
  }

  return { send, reading, setpoint: () => ({ ...state, errors: state.errors.length }), statusByte };
}
