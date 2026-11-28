import { useState } from 'react';
import { EyeIcon, EyeSlashIcon } from '@phosphor-icons/react';

interface LoginPasswordInputProps {
  id: string;
  value: string;
  onChange: (value: string) => void;
  className: string;
}

export function LoginPasswordInput({ id, value, onChange, className }: LoginPasswordInputProps) {
  const [visible, setVisible] = useState(false);
  const action = visible ? 'Hide password' : 'Show password';

  return (
    <div className="relative">
      <input
        id={id}
        name="password"
        type={visible ? 'text' : 'password'}
        autoComplete="current-password"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        required
        className={className + ' pr-12'}
      />
      <button
        type="button"
        aria-label={action}
        aria-controls={id}
        title={action}
        onClick={() => setVisible((current) => !current)}
        className="absolute inset-y-0 right-0 flex w-11 items-center justify-center rounded text-acc-500 hover:text-acc-950 focus-visible:outline focus-visible:outline-2 focus-visible:outline-brand-500 dark:text-acc-400 dark:hover:text-acc-50"
      >
        {visible ? <EyeSlashIcon size={18} aria-hidden="true" /> : <EyeIcon size={18} aria-hidden="true" />}
      </button>
    </div>
  );
}
