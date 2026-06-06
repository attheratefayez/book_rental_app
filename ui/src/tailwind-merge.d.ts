declare module "tailwind-merge" {
  export function twMerge(...inputs: (string | undefined | null | false)[]): string;
  export type ClassNameValue = string | undefined | null | false;
  export type ClassNameInput = ClassNameValue | ClassNameValue[];
  export function twJoin(...inputs: ClassNameInput[]): string;
}
