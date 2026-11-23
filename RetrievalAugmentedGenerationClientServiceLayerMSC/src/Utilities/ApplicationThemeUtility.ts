import ApplicationThemeCON from '../Constants/ApplicationThemeCON';
import ApplicationUserPreferenceKeyCON from '../Constants/ApplicationUserPreferenceKeyCON';
import ApplicationUserPreferenceUtility from './ApplicationUserPreferenceUtility';

export default class ApplicationThemeUtility {
  public static current: ApplicationThemeUtility = new ApplicationThemeUtility();

  public getSavedTheme(): string {
    const saved = ApplicationUserPreferenceUtility.current.getPreference(
      ApplicationUserPreferenceKeyCON.THEME_PREFERENCE
    );
    if (saved === ApplicationThemeCON.DARK || saved === ApplicationThemeCON.LIGHT) {
      return saved;
    }
    return ApplicationThemeCON.DARK; // Default to Dark Mode
  }

  public applyTheme(theme: string): void {
    ApplicationUserPreferenceUtility.current.setPreference(
      ApplicationUserPreferenceKeyCON.THEME_PREFERENCE,
      theme
    );
    if (typeof window === 'undefined') return;
    if (theme === ApplicationThemeCON.DARK) {
      document.documentElement.classList.add('dark');
      document.body.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
      document.body.classList.remove('dark');
    }
  }

  public toggleTheme(currentTheme: string): string {
    const nextTheme =
      currentTheme === ApplicationThemeCON.LIGHT
        ? ApplicationThemeCON.DARK
        : ApplicationThemeCON.LIGHT;
    this.applyTheme(nextTheme);
    return nextTheme;
  }
}
