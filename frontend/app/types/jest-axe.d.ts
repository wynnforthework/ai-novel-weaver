import { AxeResults } from 'jest-axe';

declare global {
  namespace jest {
    interface Matchers<R> {
      toHaveNoViolations(): R;
    }
  }
}

declare module 'jest-axe' {
  export interface JestAxe {
    (html: string | HTMLElement): Promise<AxeResults>;
    configure(options: any): JestAxe;
  }
  
  export function configureAxe(options?: any): JestAxe;
  export function axe(html: string | HTMLElement): Promise<AxeResults>;
  export function toHaveNoViolations(): jest.CustomMatcher;
}