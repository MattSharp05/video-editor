// The scene families (references/families.md): fixed, reviewed components that read only tokens and typed props.
// A new family is a studio change: schema (FAMILIES + props), a component here, a fixture, a still per style pack,
// a line in families.md and UPSTREAM.md. Never a one-off scene hidden in a film.
import type React from 'react';
import type {Family} from '../spec/schema';
import {Hook} from './hook';
import {Mechanism} from './mechanism';
import {NumberScene} from './number';
import {Comparison} from './comparison';
import {Steps} from './steps';
import {ObjectShowcase} from './object';
import {Signoff} from './signoff';

export const FAMILY_COMPONENTS: Partial<Record<Family, React.FC>> = {
  hook: Hook, mechanism: Mechanism, number: NumberScene, comparison: Comparison, steps: Steps, object: ObjectShowcase, signoff: Signoff,
};
