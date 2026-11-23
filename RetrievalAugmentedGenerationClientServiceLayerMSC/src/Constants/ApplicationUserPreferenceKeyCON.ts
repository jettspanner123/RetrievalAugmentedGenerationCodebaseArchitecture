// The single place every persisted user preference in this app goes through.
// Only one preference exists today (theme) - more get added here as the app
// grows, each as its own SCREAMING_SNAKE_CASE constant, same one-key-per-
// preference pattern as the rest of this project's sibling apps.
export default class ApplicationUserPreferenceKeyCON {
  public static readonly THEME_PREFERENCE: string = 'THEME_PREFERENCE';
}
