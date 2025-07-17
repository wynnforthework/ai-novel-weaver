# Accessibility Testing Checklist for Visualization Tools

## Automated Testing Requirements

### 1. ARIA Attributes and Roles
- [ ] All interactive elements have appropriate roles
- [ ] Form controls have proper labels and associations
- [ ] Regions are properly labeled with aria-labelledby or aria-label
- [ ] Lists and list items are properly marked up
- [ ] Buttons have descriptive aria-labels where needed

### 2. Keyboard Navigation
- [ ] All interactive elements are keyboard accessible
- [ ] Tab order is logical and follows visual flow
- [ ] Focus indicators are visible and clear
- [ ] Enter and Space keys work for custom buttons
- [ ] Escape key closes dialogs and menus

### 3. Screen Reader Support
- [ ] Images have descriptive alt text
- [ ] Complex visualizations have text alternatives
- [ ] Loading states are announced
- [ ] Error messages are accessible
- [ ] Form validation messages are associated with controls

### 4. Color and Contrast
- [ ] Color is not the only means of conveying information
- [ ] Text has sufficient contrast ratios (4.5:1 for normal text, 3:1 for large text)
- [ ] Interactive elements have sufficient contrast
- [ ] Focus indicators have sufficient contrast
- [ ] Color blindness support is available

### 5. Responsive Design
- [ ] Content is accessible at all viewport sizes
- [ ] Text can be zoomed to 200% without horizontal scrolling
- [ ] Interactive elements are at least 44px in size
- [ ] Content reflows properly when zoomed

## Manual Testing Checklist

### Screen Reader Testing
- [ ] Test with NVDA (Windows)
- [ ] Test with JAWS (Windows)
- [ ] Test with VoiceOver (macOS)
- [ ] Test with Orca (Linux)
- [ ] Verify all content is announced correctly
- [ ] Verify navigation landmarks work
- [ ] Verify form controls are properly announced

### Keyboard Navigation Testing
- [ ] Tab through all interactive elements
- [ ] Verify focus is visible at all times
- [ ] Test Enter and Space key functionality
- [ ] Test Escape key functionality
- [ ] Verify no keyboard traps exist

### Color Blindness Testing
- [ ] Test with deuteranopia simulation
- [ ] Test with protanopia simulation
- [ ] Test with tritanopia simulation
- [ ] Test with monochromacy simulation
- [ ] Verify all information is conveyed without color

### High Contrast Testing
- [ ] Test with Windows High Contrast mode
- [ ] Test with browser high contrast extensions
- [ ] Verify all content is visible
- [ ] Verify interactive elements are distinguishable

### Zoom and Magnification Testing
- [ ] Test at 200% zoom
- [ ] Test at 400% zoom
- [ ] Verify no horizontal scrolling at 200% zoom
- [ ] Verify content remains usable when magnified

## Automated Testing Tools

### Jest-Axe Integration
```javascript
import { axe, toHaveNoViolations } from 'jest-axe';

expect.extend(toHaveNoViolations);

test('should not have accessibility violations', async () => {
  const { container } = render(<VisualizationView />);
  const results = await axe(container);
  expect(results).toHaveNoViolations();
});
```

### Testing Library Accessibility Queries
```javascript
import { screen } from '@testing-library/react';

// Test for proper roles
expect(screen.getByRole('main')).toBeInTheDocument();
expect(screen.getByRole('button', { name: /生成可视化/i })).toBeInTheDocument();

// Test for proper labels
expect(screen.getByLabelText('色彩方案')).toBeInTheDocument();

// Test for proper headings
expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('可视化工具');
```

## Accessibility Validation Rules

### WCAG 2.1 AA Compliance
- [ ] Perceivable: Information and UI components must be presentable to users in ways they can perceive
- [ ] Operable: UI components and navigation must be operable
- [ ] Understandable: Information and the operation of UI must be understandable
- [ ] Robust: Content must be robust enough to be interpreted by a wide variety of user agents

### Specific Requirements for Visualization Tools

#### Color Blindness Support (Requirement 1.2, 2.2, 3.2, 4.2, 5.2, 6.2)
- [ ] Multiple color schemes available
- [ ] Patterns and textures as alternatives to color
- [ ] Text labels for all data points
- [ ] Symbols and shapes to differentiate elements

#### Screen Reader Support (Requirement 1.3, 2.4, 3.4, 4.3, 5.4, 6.3, 7.2)
- [ ] Comprehensive alt text for all visualizations
- [ ] ARIA labels and descriptions
- [ ] Proper heading structure
- [ ] Keyboard navigation support
- [ ] Live regions for dynamic content

#### Accessibility Validation (Requirement 1.5, 2.6, 3.5, 4.5, 5.5, 6.5, 7.5)
- [ ] Automated testing with axe-core
- [ ] Manual testing with assistive technologies
- [ ] Regular accessibility audits
- [ ] User testing with disabled users

## Testing Scenarios

### Visualization Generation
1. Navigate to visualization tab using keyboard only
2. Select visualization type using keyboard
3. Configure options using keyboard
4. Generate visualization and verify screen reader announces completion
5. Verify visualization has proper alt text and description

### Export and Share
1. Generate a visualization
2. Navigate to export options using keyboard
3. Select export format and options
4. Verify export process is announced to screen readers
5. Test share functionality with keyboard navigation

### Color Scheme Selection
1. Navigate to accessibility options
2. Change color scheme using keyboard
3. Verify visualization updates with new colors
4. Test with different color blindness simulations

### Error Handling
1. Trigger an error condition
2. Verify error message is announced to screen readers
3. Verify error message has sufficient contrast
4. Verify error can be dismissed with keyboard

## Continuous Integration

### Automated Checks
- Run axe-core tests on every commit
- Check color contrast ratios
- Validate ARIA attributes
- Test keyboard navigation paths

### Regular Audits
- Monthly accessibility reviews
- Quarterly user testing with disabled users
- Annual comprehensive accessibility audit
- Update checklist based on new WCAG guidelines

## Resources

- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/)
- [WebAIM Screen Reader Testing](https://webaim.org/articles/screenreader_testing/)
- [Color Universal Design](https://jfly.uni-koeln.de/color/)