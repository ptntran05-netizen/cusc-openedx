import { useEffect } from 'react';
import { getConfig } from '@edx/frontend-platform';

// Trang xac thuc mac dinh cua Open edX -> chuyen sang trang xac thuc CCCD cua CUSC
const CuscIdvRedirect = () => {
  useEffect(() => {
    window.location.replace(`${getConfig().LMS_BASE_URL}/api/cusc-idv/xac-thuc/`);
  }, []);
  return null;
};

export default CuscIdvRedirect;
