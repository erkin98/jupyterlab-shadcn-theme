import {
  JupyterFrontEnd,
  JupyterFrontEndPlugin
} from '@jupyterlab/application';
import { IThemeManager } from '@jupyterlab/apputils';

/** Built from `themePath` in package.json; the folder is the package name. */
const STYLE = 'jupyterlab-shadcn-theme/index.css';

const plugin: JupyterFrontEndPlugin<void> = {
  id: 'jupyterlab-shadcn-theme:plugin',
  description: 'shadcn/ui themes for JupyterLab, light and dark',
  autoStart: true,
  requires: [IThemeManager],
  activate: (_app: JupyterFrontEnd, manager: IThemeManager) => {
    for (const mode of ['light', 'dark'] as const) {
      manager.register({
        // JupyterLab saves this name in the user's settings: never change it.
        name: mode === 'light' ? 'shadcn Light' : 'shadcn Dark',
        isLight: mode === 'light',
        themeScrollbars: true,
        load: () => {
          // Before the CSS arrives, so it never shows the wrong colours. On <html>,
          // not <body>: the user's font settings are there and must win.
          document.documentElement.dataset.shadcnTheme = mode;
          return manager.loadCSS(STYLE);
        },
        unload: () => {
          // The manager removes our CSS, but a user's own can read this too.
          delete document.documentElement.dataset.shadcnTheme;
          return Promise.resolve(undefined);
        }
      });
    }
  }
};

export default plugin;
