/// <reference types="react-scripts" />

declare namespace NodeJS {
  interface ProcessEnv {
    readonly REACT_APP_API_PROTOCOL?: string;
    readonly REACT_APP_API_HOST?: string;
    readonly REACT_APP_API_PORT?: string;
  }
}
