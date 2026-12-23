import { describe, it, expect } from 'vitest';
import { simulateEngagement } from './simulation';
describe('simulation',()=>{it('ends at requested totals',()=>{const v=simulateEngagement({views:300,likes:20,followers:10});expect(v.at(-1)).toEqual({step:12,views:300,likes:20,followers:10});expect(v).toHaveLength(13)});it('rejects invalid numbers',()=>{expect(()=>simulateEngagement({likes:-1})).toThrow();expect(()=>simulateEngagement({views:1.5})).toThrow()})});
